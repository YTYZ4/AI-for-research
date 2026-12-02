"""Blinded packets and explicit human attestations, not simulated independent review."""
import hashlib
import json
DIMENSIONS=('structure','source_facts','readiness','instructions','mathematics','explanation')

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def packets(records,salt):
    public=[];private={}
    for index,r in enumerate(records):
        uid=hashlib.sha256((salt+str(index)+digest(r)).encode()).hexdigest()[:24]
        item={'blind_id':uid,'problem':r['problem'],'capabilities':r['capabilities'],'answer':r['answer'],'dimensions':list(DIMENSIONS)}
        public.append(item);private[uid]={'record':r,'packet_sha256':digest(item)}
    return sorted(public,key=lambda x:x['blind_id']),private

def resolve(packet,reviews):
    """Two agreeing independent reviews; disagreements remain pending for adjudication."""
    if len(reviews)!=2:return {'outcome':'review','reason':'two_independent_reviews_required'}
    if len({r.get('reviewer_id') for r in reviews})!=2 or any(not r.get('reviewer_id') for r in reviews):
        return {'outcome':'review','reason':'distinct_reviewers_required'}
    for r in reviews:
        if (r.get('packet_sha256')!=digest(packet) or r.get('independent_of_development') is not True
            or r.get('blinded') is not True or not r.get('signed_at') or not r.get('evidence')
            or set(r.get('dimensions',{}))!=set(DIMENSIONS)
            or any(v not in ('pass','fail','review') for v in r['dimensions'].values())):
            return {'outcome':'review','reason':'invalid_or_unattested_review'}
    if reviews[0]['dimensions']!=reviews[1]['dimensions']:return {'outcome':'review','reason':'adjudication_required'}
    values=reviews[0]['dimensions'].values()
    return {'outcome':'fail' if 'fail' in values else 'review' if 'review' in values else 'pass','reason':'two_agreeing_reviews'}
