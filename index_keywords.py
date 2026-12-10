"""Index explicit glossary links from an ExileData archive."""
import argparse, collections, json, re, sqlite3, zipfile
LINK = re.compile(r'\[([^\[\]|]+)(?:\|([^\[\]]+))?\]')
def build(archive, db, patch):
    with zipfile.ZipFile(archive) as z:
        def read(name): return json.loads(z.read(f'poe2-{patch}/{name}.min.json'))
        keywords, gems, skills = map(read, ('keywords','skill_gems','skills'))
    def strings(value, path=''):
        if isinstance(value, str): yield path,value
        elif isinstance(value, dict):
            for k,v in value.items(): yield from strings(v, f'{path}/{k}')
        elif isinstance(value,list):
            for i,v in enumerate(value): yield from strings(v,f'{path}/{i}')
    edges=set(); tags=set(); unknown=collections.Counter()
    for gid,g in gems.items():
        if g.get('base_item',{}).get('release_state')!='released': continue
        for tag in g.get('tags',[]): tags.add((patch,gid,tag))
        for sid in g.get('grants_skills',[]):
            for path, sentence in strings(skills.get(sid,{})):
                if not ('description' in path or '/stat_text/' in path): continue
                for match in LINK.finditer(sentence):
                    key=match[1]
                    if key not in keywords: unknown[key]+=1; continue
                    edges.add((patch,gid,sid,key,path,sentence))
    with sqlite3.connect(db) as c:
        c.execute('CREATE TABLE IF NOT EXISTS glossary (patch TEXT, keyword TEXT, term TEXT, definition TEXT, PRIMARY KEY(patch,keyword))')
        c.execute('CREATE TABLE IF NOT EXISTS gem_keyword_edges (patch TEXT, gem_id TEXT, skill_id TEXT, keyword TEXT, field TEXT, evidence TEXT, PRIMARY KEY(patch,gem_id,skill_id,keyword,field,evidence))')
        c.execute('CREATE TABLE IF NOT EXISTS gem_tags (patch TEXT, gem_id TEXT, tag TEXT, PRIMARY KEY(patch,gem_id,tag))')
        for table in ('glossary','gem_keyword_edges','gem_tags'): c.execute(f'DELETE FROM {table} WHERE patch=?',(patch,))
        c.executemany('INSERT INTO glossary VALUES (?,?,?,?)',[(patch,k,v.get('term',''),v.get('definition','')) for k,v in keywords.items()])
        c.executemany('INSERT INTO gem_keyword_edges VALUES (?,?,?,?,?,?)',sorted(edges)); c.executemany('INSERT INTO gem_tags VALUES (?,?,?)',sorted(tags))
        c.execute('CREATE INDEX IF NOT EXISTS keyword_lookup ON gem_keyword_edges(patch,keyword)')
    return {'glossary':len(keywords),'evidence_edges':len(edges),'gem_keyword_pairs':len({(r[1],r[3]) for r in edges}),'linked_gems':len({r[1] for r in edges}),'tag_pairs':len(tags),'unknown':dict(unknown)}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('--db',default='archive.db');p.add_argument('--patch',required=True);a=p.parse_args();print(json.dumps(build(a.archive,a.db,a.patch),indent=2))
