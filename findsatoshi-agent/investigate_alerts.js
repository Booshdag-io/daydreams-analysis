const fs = require('fs');
const crypto = require('crypto');
function sha256(buf){ return crypto.createHash('sha256').update(buf).digest('hex'); }

async function main(){
  // 1) Case detail (rewards + full brief)
  try {
    const c = await (await fetch('https://findsatoshi.work/api/cases/the-alert-key')).json();
    fs.writeFileSync('case_alert_key.json', JSON.stringify(c, null, 2));
    const k = c.case || c;
    console.log('CASE status:', k.status, '| cracked_at:', k.cracked_at, '| breakthrough:', k.breakthrough_reward_sats, '| clue:', k.clue_reward_sats, '| lead:', k.lead_reward_sats);
    console.log('CASE keys:', Object.keys(k).join(', '));
  } catch(e){ console.log('case ERR', e.message); }

  // 2) alert_tests.cpp @ v0.12.1 (shows how alertTests is parsed)
  const tag = 'v0.12.1';
  try {
    const cpp = await (await fetch(`https://raw.githubusercontent.com/bitcoin/bitcoin/${tag}/src/test/alert_tests.cpp`)).text();
    fs.writeFileSync('alert_tests_v0.12.1.cpp', cpp);
    console.log('\n=== alert_tests.cpp', tag, 'chars:', cpp.length);
    const lines = cpp.split('\n');
    lines.forEach((l, i) => { if (/alertTests|CAutoFile|CAlert|vch|read|open/i.test(l)) console.log(String(i + 1).padStart(4), l); });
  } catch(e){ console.log('cpp ERR', e.message); }

  // 3) alertTests binary @ v0.12.1
  try {
    const r = await fetch(`https://raw.githubusercontent.com/bitcoin/bitcoin/${tag}/src/test/data/alertTests`);
    console.log('\nalertTests status:', r.status);
    if (r.ok) {
      const buf = Buffer.from(await r.arrayBuffer());
      fs.writeFileSync('alertTests.bin', buf);
      console.log('alertTests size:', buf.length, 'sha256:', sha256(buf));
    } else {
      const list = await (await fetch(`https://api.github.com/repos/bitcoin/bitcoin/contents/src/test/data?ref=${tag}`)).json();
      if (Array.isArray(list)) console.log('data dir:', list.map(f => f.name).join(', '));
      else console.log('list err', list.message);
    }
  } catch(e){ console.log('data ERR', e.message); }

  // 4) Git history of that file (dates prove pre-2018 provenance)
  try {
    const h = await (await fetch('https://api.github.com/repos/bitcoin/bitcoin/commits?path=src/test/data/alertTests&per_page=10')).json();
    console.log('\n=== history src/test/data/alertTests ===');
    if (Array.isArray(h)) for (const c of h) console.log(c.commit.author.date, c.sha.slice(0, 10), (c.commit.message || '').split('\n')[0].slice(0, 70));
    else console.log('history err', h.message);
  } catch(e){ console.log('history ERR', e.message); }
}
main().catch(e => { console.error('FATAL', e.message); process.exit(1); });
