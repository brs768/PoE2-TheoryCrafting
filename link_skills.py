"""Build released gem-to-skill links from archive_records."""
import argparse, json, sqlite3

def link(db, patch):
    with sqlite3.connect(db) as con:
        skills = {k:json.loads(v) for k,v in con.execute("SELECT record_id,payload FROM archive_records WHERE patch=? AND category='skills'",(patch,))}
        if not skills: raise ValueError('No skills for patch')
        con.execute('CREATE TABLE IF NOT EXISTS gem_skill_links (patch TEXT, gem_id TEXT, skill_id TEXT, name TEXT, gem_type TEXT, resolved INTEGER, payload TEXT, PRIMARY KEY(patch,gem_id,skill_id))')
        con.execute('DELETE FROM gem_skill_links WHERE patch=?',(patch,))
        rows=[]
        for gid,raw in con.execute("SELECT record_id,payload FROM archive_records WHERE patch=? AND category='skill_gems'",(patch,)):
            gem=json.loads(raw); base=gem.get('base_item',{})
            if base.get('release_state')!='released': continue
            for sid in dict.fromkeys(gem.get('grants_skills',[])):
                skill=skills.get(sid); active=(skill or {}).get('active_skill',{})
                payload={'description':active.get('description'),'types':active.get('types',[]),'weapon_restrictions':active.get('weapon_restrictions',[]),'support':(skill or {}).get('support_gem'),'tags':gem.get('tags',[])}
                rows.append((patch,gid,sid,base.get('display_name',''),gem.get('gem_type',''),int(skill is not None),json.dumps(payload)))
        if not rows: raise ValueError('No released gem links')
        con.executemany('INSERT INTO gem_skill_links VALUES (?,?,?,?,?,?,?)',rows)
        return con.execute('SELECT gem_type,count(DISTINCT gem_id),count(*),sum(resolved) FROM gem_skill_links WHERE patch=? GROUP BY gem_type',(patch,)).fetchall()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--db',default='archive.db');p.add_argument('--patch',required=True);a=p.parse_args();print(json.dumps(link(a.db,a.patch)))
