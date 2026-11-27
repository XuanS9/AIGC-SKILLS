#!/usr/bin/env python3
"""Review shot timing without imposing a fixed shot length.

3 seconds is the base review threshold for fixed/dialogue/micro-move shots;
quantified large camera movements get dynamic physical windows (5s/8s/12s).
Equal runs and overly choppy runs trigger warnings, not hard failures.
Strict mode checks hash-bound review evidence, not acting or cut semantics.
Four-section and <=30s Clip constraints remain in director_contract_lint.
"""
from __future__ import annotations
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys
import director_contract_lint as contract

REVIEW_THRESHOLD = Decimal(3)
TALKING_HEAD_MAX_SEC = Decimal(8)
TALKING_HEAD_MIN_DIAL_SEC = Decimal(6)
CONSECUTIVE_SPEAKER_MAX_SEC = Decimal(8)
CONSECUTIVE_SPEAKER_MIN_DIAL_SEC = Decimal(6)
CONSECUTIVE_SPEAKER_MIN_SHOT_DIAL_SEC = Decimal(2)
SINGLE_SPEAKER_MONOLOGUE_WARN_SEC = Decimal('5.5')
SINGLE_SPEAKER_MONOLOGUE_MIN_DIAL_SEC = Decimal('5.0')
SPEAKER_TIGHT_RANK = 4
SILENT_FACE_REVIEW_SEC = Decimal('3.0')
EXTREME_STATIC_SILENT_FACE_MAX_SEC = Decimal('6.0')
CONSECUTIVE_SILENT_FACE_WARN_SEC = Decimal('4.5')
OFFSCREEN_SPEAKER_RE = re.compile(r'^\s*(?:画外|旁白|画外音)')
MIN_EQUAL_RUN = 4
MIN_CHOPPY_RUN = 5
CHOPPY_MAX_SEC = Decimal('2.5')
CHOPPY_MIN_CLIP_SEC = Decimal(12)
# Each [具体情节] segment "0s-3s｜景别｜视场角N°": a segment whose shot size opens
# with a cut word ("切至…") starts a new shot; any other segment continues the
# current shot (one continuous take across segments).
CUT_OPEN = re.compile(r'^(?:切至|切到|切回|硬切|反打|甩镜)')
EMPTY_REASONS = {'情绪需要','对白未完','凑30秒','保持电影感','超过3秒','同意','已复核'}


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def reason_valid(value):
    return isinstance(value,str) and len(value.strip())>=12 and value.strip().rstrip('。.!！') not in EMPTY_REASONS


OTS_FOREGROUND_RE = re.compile(
    r'(?:越过|透过|从)[^，。；\n]{0,16}(?:虚化|虚焦|暗)?(?:肩背|侧肩|肩沿|肩头|后脑|背影)'
    r'|前景[^，。；\n]{0,14}(?:虚化|虚焦|暗)?(?:肩背|侧肩|肩沿|肩头|后脑|背影)'
)


def _strip_ots_foreground(photo_text):
    return OTS_FOREGROUND_RE.sub('', contract.OFFSCREEN_MENTION_RE.sub('', photo_text))


def _shot_face_subject(size_text, photo_text, cast):
    for name in cast:
        if name in size_text:
            return name
    cleaned_photo = _strip_ots_foreground(photo_text)
    for name in cast:
        if name in cleaned_photo:
            return name
    return cast[0] if len(cast) == 1 else ''


def _dialogue_speaker_name(line, cast):
    speaker_desc = line.get('speaker', '').strip()
    matched = next((n for n in cast if speaker_desc.startswith(n)), None)
    if matched:
        return matched
    return speaker_desc[:12]


def _is_on_camera_dialogue(line, size_text, photo_text, cast):
    speaker_desc = line.get('speaker', '')
    if OFFSCREEN_SPEAKER_RE.match(speaker_desc):
        return False
    speaker_name = next((n for n in cast if speaker_desc.strip().startswith(n)), None)
    if speaker_name:
        cleaned_photo = _strip_ots_foreground(photo_text)
        if speaker_name not in (size_text + ' ' + cleaned_photo):
            return False
    return True


def extract_shots(text):
    """One shot per segment that opens with a cut word; other segments continue the shot."""
    result=[]
    for clip in contract.parse_clips(text):
        blocks={n:c for n,_,c in contract.split_blocks(clip.body)}
        scene=blocks.get('具体情节','')
        dial=[d for d in contract.audio_lines(blocks.get('声音','')) if not (contract.HM.match(d['text']) and d['start']==0)]
        cast=contract.cast_names(blocks.get('角色',''))
        people_m=contract.PEOPLE.search(blocks.get('角色',''))
        people_n=int(people_m.group(1)) if people_m else None
        stillness_exempt=bool(contract.STILLNESS_EXEMPT_RE.search(clip.metadata))
        local=[]
        cameras=[]
        meta=[]
        for seg in contract.split_segments(scene):
            size,move=seg['size'],seg['move']
            start,finish=seg['start'],seg['end']
            photo_text=' '.join(seg['fields'].get('摄影',[]))
            expr_text=' '.join(seg['fields'].get('演出',[]))
            opens_cut=bool(CUT_OPEN.match(size))
            same=local and not opens_cut
            label=f'{size}，{move}：{seg["raw"]}'
            if same:
                local[-1]['end']=float(finish)
                local[-1]['duration']=float(finish-Decimal(str(local[-1]['start'])))
                local[-1]['content']+='\n'+label
                cameras[-1]+='，随后'+move
                meta[-1]['sizes'].append(size)
                meta[-1]['size']+=' '+size
                meta[-1]['photo']+=' '+photo_text
                meta[-1]['expr']+=' '+expr_text
            else:
                sid=(local[-1]['shot_id']+1) if local else 1
                local.append(dict(clip_id=clip.name,shot_id=sid,start=float(start),end=float(finish),duration=float(finish-start),content=label))
                cameras.append(move)
                meta.append(dict(size=size,sizes=[size],photo=photo_text,expr=expr_text))
        for shot,cam_text,m in zip(local,cameras,meta):
            shot['content_sha256']=digest(shot['content'])
            threshold,motion_kind=contract.motion_review_threshold(cam_text,REVIEW_THRESHOLD)
            shot['review_threshold']=float(threshold)
            shot['motion_kind']=motion_kind
            cam_kind,_=contract.camera_kind(cam_text)
            shot['camera_kind']=cam_kind
            ranks=[r for r in (contract.size_rank(sz) for sz in m['sizes']) if r is not None]
            shot['size_rank']=min(ranks) if ranks else None
            shot['is_face_closeup']=(
                all(contract.is_face_closeup_segment(sz,m['photo'],m['expr'],people_n) for sz in m['sizes'])
                if m['sizes'] else False
            )
            shot['stillness_exempt']=stillness_exempt
            shot['face_subject']=_shot_face_subject(m['size'],m['photo'],cast) if shot['is_face_closeup'] else ''
            weak_hits,muscle_zones=contract.facial_expression_profile(m['expr']) if shot['is_face_closeup'] else ([],0)
            shot['weak_expression_hits']=weak_hits
            shot['facial_muscle_zones']=muscle_zones
            freeze_lead=contract.delayed_freeze_seconds(cam_text)
            shot['delayed_freeze_seconds']=float(freeze_lead) if freeze_lead is not None else 0.0
            s_start,s_end=Decimal(str(shot['start'])),Decimal(str(shot['end']))
            overlap=sum((min(s_end,d['end'])-max(s_start,d['start']) for d in dial if d['start']<s_end and d['end']>s_start),Decimal(0))
            on_cam=Decimal(0)
            on_cam_speakers={}
            for d in dial:
                if d['start']<s_end and d['end']>s_start and _is_on_camera_dialogue(d,m['size'],m['photo'],cast):
                    part=min(s_end,d['end'])-max(s_start,d['start'])
                    on_cam+=part
                    sp=_dialogue_speaker_name(d,cast)
                    on_cam_speakers[sp]=on_cam_speakers.get(sp,Decimal(0))+part
            shot['people_count']=people_n
            shot['dialogue_seconds']=float(overlap)
            shot['on_camera_dialogue_seconds']=float(on_cam)
            shot['on_camera_speaker']=next(iter(on_cam_speakers)) if len(on_cam_speakers)==1 else ''
        result.extend(local)
    return result


def validate(text,review=None,strict_review=False,clip_ids=None):
    errors,_=contract.check_document(text)
    shots=extract_shots(text)
    if clip_ids is not None:
        known={c.name for c in contract.parse_clips(text)}
        if not set(clip_ids).issubset(known):errors.append('节奏复核Clip范围不存在')
        shots=[s for s in shots if s['clip_id'] in clip_ids]
    long=[s for s in shots if Decimal(str(s['duration']))>Decimal(str(s['review_threshold']))]
    silent_face_warns=[]
    for s in shots:
        dur=Decimal(str(s['duration']))
        on_cam_dial=Decimal(str(s.get('on_camera_dialogue_seconds',0)))
        if (dur>TALKING_HEAD_MAX_SEC
                and Decimal(str(s['review_threshold']))<=Decimal(5)
                and on_cam_dial>=TALKING_HEAD_MIN_DIAL_SEC):
            errors.append(
                f"超长站桩干聊拦截 {s['clip_id']}/{s['shot_id']}：{s['duration']:g}秒单镜承载"
                f" {s['on_camera_dialogue_seconds']:g}秒画内连续对白且无大幅实体运镜（阈值≤{TALKING_HEAD_MAX_SEC:g}秒）；"
                "请切入听者反打、物件/手部插镜或动作调度，不可靠填复核理由放行"
            )
        if s.get('is_face_closeup') and on_cam_dial==0:
            is_static=s.get('camera_kind') in (None,'固定')
            if is_static and dur>EXTREME_STATIC_SILENT_FACE_MAX_SEC and not s.get('stillness_exempt'):
                errors.append(
                    f"超长纯固定静脸拦截 {s['clip_id']}/{s['shot_id']}：{s['duration']:g}秒纯固定无开口人脸近景/特写"
                    f"（极端硬上限≤{EXTREME_STATIC_SILENT_FACE_MAX_SEC:g}秒）；超过6秒无运镜无开口静脸在AI生成中极易僵死漂移，"
                    "请拆分、加入缓推或切入对手/手部/环境呼吸（有意静默留白须在块外声明“静默留白豁免：<理由>”并补严格复核）"
                )
            elif dur>SILENT_FACE_REVIEW_SEC:
                weak_hits=s.get('weak_expression_hits') or []
                hint=f"（含弱词“{'、'.join(weak_hits[:2])}”，注意避免演成呆滞）" if weak_hits else ''
                silent_face_warns.append(
                    f"静脸特写递进复核 {s['clip_id']}/{s['shot_id']}：{s['duration']:g}秒无开口人脸近景/特写{hint}；"
                    "非硬上限，请核查是否有清晰可读的眼神任务、呼吸或情绪递进（有意凝视/留白凭复核依据可保留）"
                )
    runs=[]
    choppy_runs=[]
    monologue_warns=[]
    for clip_id in dict.fromkeys(s['clip_id'] for s in shots):
        local=[s for s in shots if s['clip_id']==clip_id];a=0
        while a<len(local):
            z=a+1
            while z<len(local) and local[z]['duration']==local[a]['duration']:z+=1
            if z-a>=MIN_EQUAL_RUN:runs.append(dict(clip_id=clip_id,shot_ids=[s['shot_id'] for s in local[a:z]],duration=local[a]['duration']))
            a=z
        chained_shot_ids=set()
        a=0
        while a<len(local):
            sp=local[a].get('on_camera_speaker','')
            people_n=local[a].get('people_count')
            rank=local[a].get('size_rank')
            if (people_n is not None and people_n>=2 and sp
                    and rank is not None and rank>=SPEAKER_TIGHT_RANK
                    and Decimal(str(local[a]['review_threshold']))<=Decimal(5)
                    and Decimal(str(local[a].get('on_camera_dialogue_seconds',0)))>=CONSECUTIVE_SPEAKER_MIN_SHOT_DIAL_SEC):
                z=a+1
                while (z<len(local)
                       and local[z].get('on_camera_speaker','')==sp
                       and local[z].get('size_rank') is not None and local[z]['size_rank']>=SPEAKER_TIGHT_RANK
                       and Decimal(str(local[z]['review_threshold']))<=Decimal(5)
                       and Decimal(str(local[z].get('on_camera_dialogue_seconds',0)))>=CONSECUTIVE_SPEAKER_MIN_SHOT_DIAL_SEC):
                    z+=1
                if z-a>=2:
                    total_dur=sum((Decimal(str(x['duration'])) for x in local[a:z]),Decimal(0))
                    total_dial=sum((Decimal(str(x.get('on_camera_dialogue_seconds',0))) for x in local[a:z]),Decimal(0))
                    if total_dur>CONSECUTIVE_SPEAKER_MAX_SEC and total_dial>=CONSECUTIVE_SPEAKER_MIN_DIAL_SEC:
                        ids=[x['shot_id'] for x in local[a:z]]
                        chained_shot_ids.update(ids)
                        errors.append(
                            f"连续同说话人正拍拦截 {clip_id} 镜{ids}：连续 {len(ids)} 镜黏拍同一说话人“{sp}”"
                            f"（累计 {total_dur:g}秒、正拍对白 {total_dial:g}秒，阈值≤{CONSECUTIVE_SPEAKER_MAX_SEC:g}秒）；"
                            "禁止将长独白拆成连续多镜只拍说话人（过肩虚焦肩背不计听众反应），"
                            "请以 L-Cut 切出听者正脸（闭唇）、手部/武器局部或旁观者/巨物反应托举剧情，不可靠填复核理由放行"
                        )
                a=z
            else:
                a+=1
        for s in local:
            if s['shot_id'] in chained_shot_ids:
                continue
            people_n=s.get('people_count')
            rank=s.get('size_rank')
            sp=s.get('on_camera_speaker','')
            dur=Decimal(str(s['duration']))
            on_cam=Decimal(str(s.get('on_camera_dialogue_seconds',0)))
            if (people_n is not None and people_n>=2 and sp
                    and rank is not None and rank>=SPEAKER_TIGHT_RANK
                    and Decimal(str(s['review_threshold']))<=Decimal(5)
                    and dur>SINGLE_SPEAKER_MONOLOGUE_WARN_SEC and dur<=TALKING_HEAD_MAX_SEC
                    and on_cam>=SINGLE_SPEAKER_MONOLOGUE_MIN_DIAL_SEC):
                monologue_warns.append(
                    f"说话人独角戏复核 {clip_id}/{s['shot_id']}：{s['duration']:g}秒近/中近景连续正拍同一说话人“{sp}”"
                    f"（正拍对白 {on_cam:g}秒）；多人场建议核查是否应以 L-Cut 切出听者正脸（闭唇）、手部或旁观者反应托举台词张力"
                )
        a=0
        while a<len(local):
            if local[a].get('is_face_closeup') and Decimal(str(local[a].get('on_camera_dialogue_seconds',0)))==0:
                subj=local[a].get('face_subject','')
                z=a+1
                while (z<len(local)
                       and local[z].get('is_face_closeup')
                       and Decimal(str(local[z].get('on_camera_dialogue_seconds',0)))==0
                       and local[z].get('face_subject','')==subj):
                    z+=1
                if z-a>=2:
                    total=sum((Decimal(str(x['duration'])) for x in local[a:z]),Decimal(0))
                    if total>CONSECUTIVE_SILENT_FACE_WARN_SEC:
                        ids=[x['shot_id'] for x in local[a:z]]
                        silent_face_warns.append(
                            f"连续静脸停留复核 {clip_id} 镜{ids}：连续停在同一静脸累计 {total:g}秒；"
                            "非硬上限，请核查两镜间是否有明确递进或尺度反差，或是否穿插说话人/手部切镜更有呼吸"
                        )
                a=z
            else:
                a+=1
        if local and Decimal(str(local[-1]['end']))>=CHOPPY_MIN_CLIP_SEC:
            story=[s for s in local if not (s['start']==0 and Decimal(str(s['duration']))<=Decimal('1.5'))]
            a=0
            while a<len(story):
                if Decimal(str(story[a]['duration']))<=CHOPPY_MAX_SEC:
                    z=a+1
                    while z<len(story) and Decimal(str(story[z]['duration']))<=CHOPPY_MAX_SEC:z+=1
                    if z-a>=MIN_CHOPPY_RUN:
                        choppy_runs.append(dict(clip_id=clip_id,shot_ids=[s['shot_id'] for s in story[a:z]]))
                    a=z
                else:
                    a+=1
    warnings=[
        (f"长镜复核 {s['clip_id']}/{s['shot_id']}：{s['duration']:g}秒（{s['motion_kind']}动态阈值 {s['review_threshold']:g}秒）；非硬上限"
         if s.get('motion_kind')
         else f"长镜复核 {s['clip_id']}/{s['shot_id']}：{s['duration']:g}秒；非3秒硬上限")
        for s in long
    ]
    warnings += silent_face_warns
    warnings += monologue_warns
    warnings += [f"等长镜头复核 {r['clip_id']}：连续镜{r['shot_ids']}均{r['duration']:g}秒；不要随机改秒数" for r in runs]
    warnings += [f"碎切节奏复核 {r['clip_id']}：连续镜{r['shot_ids']}均≤{CHOPPY_MAX_SEC:g}秒；核查是否过度切碎，缺少长短变速呼吸或 4–8 秒大幅主运镜释放" for r in choppy_runs]
    if review is not None:
        if not isinstance(review,dict):return errors+['节奏复核记录须为JSON对象'],warnings,shots
        if review.get('file_sha256')!=digest(text):errors.append('节奏复核全文哈希漂移')
        if clip_ids is not None and review.get('scope')!=list(clip_ids):errors.append('节奏复核声明范围漂移')
        entries=review.get('shots',[])
        if not isinstance(entries,list):errors.append('shots复核记录须为列表');entries=[]
        by={};actual={(s['clip_id'],s['shot_id']):s for s in shots}
        for entry in entries:
            if not isinstance(entry,dict):errors.append('非法镜头复核记录');continue
            key=(entry.get('clip_id'),entry.get('shot_id'))
            if key in by:errors.append('镜头复核记录重复：'+str(key))
            by[key]=entry
            if key not in actual:errors.append('镜头复核记录范围漂移：'+str(key));continue
            shot=actual[key]
            if entry.get('time_range_seconds')!=[shot['start'],shot['end']] or entry.get('content_sha256')!=shot['content_sha256']:errors.append('镜头复核区间/镜文哈希漂移：'+str(key))
            if not all(reason_valid(entry.get(field)) for field in ('watch_task','timing_basis','cut_reason')):errors.append('缺少具体观看/估时/切点依据：'+str(key))
        for shot in long:
            if (shot['clip_id'],shot['shot_id']) not in by:errors.append('缺少长镜复核记录：'+str((shot['clip_id'],shot['shot_id'])))
        equal=review.get('equal_run_reviews',[])
        if not isinstance(equal,list):errors.append('等长镜头复核记录须为列表');equal=[]
        for run in runs:
            matched=[e for e in equal if isinstance(e,dict) and e.get('clip_id')==run['clip_id'] and e.get('shot_ids')==run['shot_ids'] and reason_valid(e.get('reason'))]
            if len(matched)!=1:errors.append('缺少或重复等长镜头复核结论：'+str(run))
        for entry in equal:
            if not isinstance(entry,dict) or not any(entry.get('clip_id')==r['clip_id'] and entry.get('shot_ids')==r['shot_ids'] for r in runs):errors.append('等长镜头复核范围漂移')
    elif strict_review and (long or runs):
        errors.append('节奏复核记录缺失：长镜/等长警告须绑定当前文本')
    return errors,warnings,shots


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--file',type=Path,required=True)
    p.add_argument('--review',type=Path)
    p.add_argument('--clip',action='append',dest='clip_ids',help='限定本轮Clip，可重复；记录scope须一致')
    p.add_argument('--strict-review',action='store_true')
    p.add_argument('--report',type=Path)
    args=p.parse_args()
    try:
        text=args.file.read_text(encoding='utf-8-sig');review=json.loads(args.review.read_text(encoding='utf-8-sig')) if args.review else None
        errors,warnings,shots=validate(text,review,args.strict_review,args.clip_ids)
    except (OSError,ValueError,TypeError,KeyError) as e:
        print('INPUT ERROR: '+str(e),file=sys.stderr);return 2
    if args.report:args.report.write_text(json.dumps(dict(state='failed' if errors else 'passed_text_only',errors=errors,warnings=warnings,shots=shots,scope='文字结构及复核证据；不是表演/剪接实测'),ensure_ascii=False,indent=2)+'\n')
    for message in warnings:print('WARN: '+message)
    for message in errors:print('FAIL: '+message)
    print(('FAIL' if errors else 'PASS')+'：变长镜头复核；未验证真实表演/口型/剪接。')
    return bool(errors)


if __name__=='__main__':sys.exit(main())
