"""Measure opaque foreground/background pairs in the actual Chrome desktop."""

import argparse
import os
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

CHECK = r"""async () => {
    const samples = {
      Python: '# note\ndef size(x):\n  return "test" + str(42)',
      JavaScript: 'const message = "hello"; // note\nalert(10);',
      JSON: '{"value":42, "ok":true}',
      CSS: 'h1 { color: red; margin: 10px }',
      SQL: "SELECT 42 AS answer, 'word' FROM words;"
    };
    const components = ['#tree .active span:last-child','#tree .node-group span:last-child',
      '#sidebarFoot button', '#toolbar [data-act=settings]', 'article h1',
      'article .measure small','article .measure output', '.panel-head',
      '[data-pinned] button:not(:disabled) span','.ops-counts button','button.primary'];
    const rgb = c=>c.match(/[\d.]+/g).map(Number);
    const lum = c=>rgb(c).slice(0,3).reduce((s,v,i)=>{
      const x=v/255;
      return s + (x<=.04045?x/12.92:((x+.055)/1.055)**2.4)*[.2126,.7152,.0722][i]
    },.05);
    function pair(el){
      const fg=getComputedStyle(el).color;
      let bg;
      for(let n=el;n;n=n.parentElement){
        bg=getComputedStyle(n).backgroundColor;
        if(rgb(bg).length===3)break;
        if(rgb(bg)[3])throw new Error('translucent background '+bg);
      }
      if(rgb(bg).length!==3 || rgb(fg).length!==3)throw new Error('missing opaque pair');
      const ratio=lum(fg)/lum(bg);
      return [Math.max(ratio,1/ratio),fg,bg];
    }
    const box=document.createElement('div');
    box.className='dev';
    box.style.cssText='position:fixed;top:50px;left:0;width:500px;height:250px';
    document.body.append(box);
    const button=document.createElement('button');
    button.className='primary';
    button.innerText='Apply settings';
    box.append(button);
    const rows=[];
    for(const name of ['Classic','Modern']) for(const light of ['light','dark'])
      for(const accent of ['Navy','Cobalt','Plum','Slate']){
        Object.assign(state.prefs,{interface:name+' Workstation',theme:'Classic '+light,accent,motion:'Reduced'});
        applyPrefs();
        drawTree();
        const setting=[name,light,accent].join('/');
        for(const css of components){
          const el=[...document.querySelectorAll(css)].find(x=>x.getClientRects().length);
          if(!el) throw new Error('Missing control '+css);
          rows.push([setting,css,...pair(el)]);
        }
        for(const [language,text] of Object.entries(samples)){
          const cm=PascalEditor.create(box,text,language);
          await new Promise(requestAnimationFrame);
          const tokens=[...box.querySelectorAll('.cm-line span')];
          if(!tokens.length)throw new Error('No syntax tokens for '+language);
          for(const el of tokens)rows.push([setting,language,...pair(el)]);
          cm.destroy();
        }
      }
    return rows;
}"""


def check(binary):
    from pascal.desktop import Desktop, serve

    with tempfile.TemporaryDirectory() as tmp:
        os.environ["PASCAL_DATA_DIR"] = tmp
        app = Desktop()
        server, url = serve(app)
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=binary, headless=True, args=["--disable-gpu"]
                )
                page = browser.new_page(viewport={"width": 1366, "height": 900})
                page.goto(url)
                page.get_by_role("button", name="Use defaults", exact=True).click()
                page.locator("#dialog").wait_for(state="hidden")
                page.locator(".ops-counts button").first.wait_for()
                rows = page.evaluate(CHECK)
                browser.close()
        finally:
            app.close()
            server.shutdown()
            server.server_close()
    problems = [r for r in rows if r[2] < 4.5]
    print(
        f"16 appearance combinations, {len(rows)} samples, minimum {min(r[2] for r in rows):.3f} to 1."
    )
    if problems:
        for row in sorted({tuple(r) for r in problems})[:15]:
            print(*row)
        raise AssertionError(f"{len(problems)} text samples below 4.5 to 1")
    print(
        "PASS 11 shell and dashboard selectors, Python, JavaScript, JSON, CSS and SQL syntax tokens."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", required=True)
    check(parser.parse_args().browser)
