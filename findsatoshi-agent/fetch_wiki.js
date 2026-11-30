const fs = require('fs');

async function main() {
  // Get the sample alert from Protocol documentation page archived 2018-06-29
  const url = 'https://web.archive.org/web/20180629235228/https://en.bitcoin.it/wiki/Protocol_documentation';
  const res = await fetch(url);
  const html = await res.text();
  fs.writeFileSync('protocol_doc_2018.html', html);
  console.log('Protocol doc saved, length:', html.length);

  // Search for alert related content
  const lines = html.split('\n');
  lines.forEach((l, i) => {
    if (/(signature|pubkey|04fc97|hex|alert)/i.test(l)) {
      console.log(i, l.substring(0, 300));
    }
  });
}

main().catch(e => { console.error('ERR', e.message); process.exit(1); });