import argparse, re, sqlite3, json
RULES={'impale': {
 'prevents_extraction': r'\bcannot extract impales?\b',
 'applies': r'\b(?:inflicts? (?:an additional |\d+ additional )?impales?|impales? enemies|impale on|chance to impale|can impale)\b',
 'amplifies': r'\b(?:more|increased) impale magnitude\b',
 'changes_damage_basis': r'\bimpale with cold damage as though it was physical\b',
 'extracts': r'(?<!cannot )\bextracts? impales?\b',
}}
def classify(keyword, evidence):
    plain=re.sub(r'\[([^\]|]+)(?:\|([^\]]+))?\]',lambda m:m[2] or m[1],evidence).lower()
    roles={role for role,pattern in RULES.get(keyword.lower(),{}).items() if re.search(pattern,plain)}
    if 'prevents_extraction' in roles: roles.discard('extracts')
    return sorted(roles or {'unclassified'})
def build(db,patch):
    with sqlite3.connect(db) as c:
        c.execute('CREATE TABLE IF NOT EXISTS mechanic_roles (patch TEXT, gem_id TEXT, skill_id TEXT, keyword TEXT, field TEXT, evidence TEXT, role TEXT, PRIMARY KEY(patch,gem_id,skill_id,keyword,field,evidence,role))')
        c.execute('DELETE FROM mechanic_roles WHERE patch=?',(patch,))
        rows=c.execute('SELECT patch,gem_id,skill_id,keyword,field,evidence FROM gem_keyword_edges WHERE patch=?',(patch,)).fetchall()
        c.executemany('INSERT INTO mechanic_roles VALUES (?,?,?,?,?,?,?)',(r+(role,) for r in rows for role in classify(r[3],r[5])))
        return c.execute('SELECT role,count(*) FROM mechanic_roles WHERE patch=? GROUP BY role',(patch,)).fetchall()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--db',default='archive.db');p.add_argument('--patch',required=True);a=p.parse_args();print(json.dumps(build(a.db,a.patch)))
