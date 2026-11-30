"""Author-requested ancient/Byzantine scholarly authority extension."""
import hashlib
import json
from corpus_membership import project_review

CID = 'tp_ancient_scholar_authority'
SCHEME = 'scripts/inputs/ancient_authority_scheme_2026-11-27.json'
REVIEW = 'scripts/inputs/ancient_authority_review_2026-11-27.json'
METHOD = 'agent_contextual_ancient_authority_1'
SUFFIX = ' Agent interpretation; author item-level review pending; no fresh image inspection.'


def load_original(root):
    return tuple(json.loads((root/p).read_text()) for p in (SCHEME,REVIEW))


def load(root):
    scheme, review = load_original(root)
    return scheme, project_review(root, review)


def check(root,data,scheme,review):
    active={r['item_id'] for r in data['annotations'] if r['category_id']=='in_comparison_1482_1705' and r['value']=='yes'}
    held=set(json.loads((root/'scripts/inputs/temporary_corpus_hold_2026-11-23.json').read_text())['item_ids'])
    if len(active)!=762 or active&held or set(review['items'])!=active or set(review['scope_item_ids'])!=active:
        raise ValueError('Ancient-authority active population differs')
    if scheme['category_id']!=CID or review['scheme_version']!=scheme['version']:
        raise ValueError('Ancient-authority scheme differs')
    pages={r['item_id']:r for r in data['title_pages']}
    prior=json.loads((root/'scripts/inputs/semantic_review.json').read_text())['items']
    old_visual=json.loads((root/'scripts/inputs/euclid_use_review_2026-11-23.json').read_text())['items']
    for p,digest in review['release_dependency_sha256'].items():
        if hashlib.sha256((root/p).read_bytes()).hexdigest()!=digest:
            raise ValueError('Ancient-authority dependency changed: '+p)
    for k,r in review['items'].items():
        if r['value'] not in scheme['allowed_values'] or not r['rationale'] or r['new_image_inspection'] is not False:
            raise ValueError('Invalid ancient-authority reading: '+k)
        available=k in prior
        if not available:
            if r['value']!='unassessed' or r['transcription_sha256'] is not None or r['evidence'] or r['prior_witness'] is not None or r['title_text_path']:
                raise ValueError('Unassessed ancient authority carries a reading: '+k)
            continue
        if r['value']=='unassessed' or r['prior_witness']!=prior[k]['witness'] or r['title_text_path']!=pages[k]['transcription_path']:
            raise ValueError('Ancient-authority witness/coverage differs: '+k)
        text=(root/r['title_text_path']).read_text()
        if hashlib.sha256(text.encode()).hexdigest()!=r['transcription_sha256'] or r['transcription_sha256']!=prior[k]['transcription_sha256']:
            raise ValueError('Ancient-authority title text differs: '+k)
        if r['value'] in {'yes','uncertain'} and (not r['evidence'] or not r['subtype'] or not r['scholars']):
            raise ValueError('Missing positive/uncertain ancient-authority evidence: '+k)
        if r['value']=='no' and r['evidence']:
            raise ValueError('Unexpected positive evidence on negative reading: '+k)
        for ev in r['evidence']:
            if ev['basis']=='retained_own_item_title_text':
                start,end=ev['start_offset'],ev['end_offset']
                if ev['source_reference']!=r['title_text_path'] or not 0<=start<end<=len(text) or text[start:end]!=ev['wording']:
                    raise ValueError('Ancient-authority literal span differs: '+k)
            elif ev['basis']=='prior_own_item_visual_reading':
                old=old_visual[k]['decisions']['euclid_use_authority']
                ref=f'scripts/inputs/euclid_use_review_2026-11-23.json#/items/{k}/decisions/euclid_use_authority'
                if old['value']!='yes' or ev['source_reference']!=ref or ev['prior_evidence']!=old['evidence'] or ev['wording']!=old['evidence']['wording'] or old_visual[k]['prior_witness']!=r['prior_witness']:
                    raise ValueError('Ancient-authority prior visual evidence differs: '+k)
                if 'start_offset' in ev or 'end_offset' in ev or not r['prior_witness'].get('image_sha256'):
                    raise ValueError('Invented visual coordinates/missing witness: '+k)
            else:
                raise ValueError('Unsupported ancient-authority evidence basis: '+k)
    return active


def add_scheme(root,category):
    scheme,_=load(root)
    category(CID,'source_reviewed',scheme['label'],scheme['definition']+' Exclusions: '+' '.join(scheme['exclusions']),
        'enum',scheme['allowed_values'],scheme['scope']+' Separate extension; original 23-category core unchanged. Rules: '+SCHEME+'; complete decisions and source bases: '+REVIEW)


def add_readings(root,tables,annotation,ident,evidence_links):
    scheme,review=load(root);check(root,tables,scheme,review)
    for k,r in sorted(review['items'].items()):
        ref=REVIEW+'#/items/'+k
        annotation(k,CID,r['value'],METHOD,ref,'unreviewed' if r['value']=='unassessed' else 'reviewed')
        tables['annotations'][-1]['notes']=r['rationale']+SUFFIX
        for ev in r['evidence']:
            if ev['basis']!='retained_own_item_title_text':
                continue
            start,end=ev['start_offset'],ev['end_offset']
            sid=ident('segment',k,'ancient-scholar-authority-1',start,end)
            tables['segments'].append(dict(segment_id=sid,item_id=k,segment_order='',category_id='reviewed_wording',
                text=ev['wording'],start_offset=start,end_offset=end,review_status='reviewed',source_reference=ref,
                notes='Ancient/Byzantine scholarly-authority interpretation of retained own-item text. Scope, subtype, scholars, witness and rationale in extension input; no fresh image inspection.'))
            evidence_links.add((ident('ann',k,CID),sid))


def validate(root,data):
    scheme,review=load(root);expected=check(root,data,scheme,review)
    rows=[a for a in data['annotations'] if a['category_id']==CID]
    if len(rows)!=762 or {a['item_id'] for a in rows}!=expected:
        raise ValueError('Ancient-authority export incomplete/out of scope')
    segments={s['segment_id']:s for s in data['segments']};links={}
    for link in data['annotation_evidence']:
        links.setdefault(link['annotation_id'],[]).append(segments[link['segment_id']])
    for a in rows:
        k=a['item_id'];r=review['items'][k];ref=REVIEW+'#/items/'+k
        if (a['value'],a['method'],a['source_reference'],a['notes'],a['review_status'])!=(r['value'],METHOD,ref,r['rationale']+SUFFIX,'unreviewed' if r['value']=='unassessed' else 'reviewed'):
            raise ValueError('Ancient-authority export differs from input: '+k)
        spans=links.get(a['annotation_id'],[])
        expected_spans=sorted((ev['start_offset'],ev['end_offset'],ev['wording']) for ev in r['evidence'] if ev['basis']=='retained_own_item_title_text')
        if any(s['source_reference']!=ref or s['category_id']!='reviewed_wording' for s in spans) or sorted((int(s['start_offset']),int(s['end_offset']),s['text']) for s in spans)!=expected_spans:
            raise ValueError('Ancient-authority exported evidence differs: '+k)
    cats=[c for c in data['classification_scheme'] if c['category_id']==CID]
    assessed=sum(r['value']!='unassessed' for r in review['items'].values())
    if len(cats)!=1 or (cats[0]['coverage_items'],cats[0]['coverage_total'],cats[0]['coverage_status'])!=(str(assessed),'762','full'):
        raise ValueError('Ancient-authority schema coverage differs')
    return len(rows),assessed
