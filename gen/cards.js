// Превращает HTML карточек из social/cards в PNG 1080x1350 и удаляет HTML.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const dir = path.join(__dirname, '..', 'social', 'cards') + '/';
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  for (const f of fs.readdirSync(dir).filter(x => x.endsWith('.html'))) {
    await p.goto('file://' + dir + f);
    console.log(f, await p.evaluate(() => document.documentElement.scrollHeight));
    await p.screenshot({ path: dir + f.replace('.html', '.png') }); fs.unlinkSync(dir + f);
  }
  await b.close();
})();
