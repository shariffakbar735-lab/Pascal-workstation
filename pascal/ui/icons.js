"use strict";
const drawings = {
  pin:'<path d="m14 3 7 7-3 1-4 5v3l-9-9h3l5-4zm-4 11-7 7" stroke="currentColor" fill="none" stroke-width="1.7"/>',
  home: '<path fill="#a4afca" d="M2 11 12 3l10 8-2 2-1-1v9H5v-9l-1 1z"/><path fill="#e0e7ef" d="m5 10 7-5 7 5v10h-5v-7H9v7H5z"/>',
  monitor:
    '<path fill="#b9c4d4" d="M2 3h20v14H2z"/><path fill="#3b568a" d="M5 6h14v8H5z"/><path fill="#bbc6d3" d="M9 17h6v3h4v2H5v-2h4z"/><path d="m7 8 2 2-2 2m4 0h4" fill="none" stroke="#f2f6ff"/>',
  folder:
    '<path fill="#d09a42" d="M2 6h7l2 2h10v12H2z"/><path fill="#eed08b" d="M2 10h20l-3 10H2z"/><path d="M4 12h13" stroke="#fff2bf"/>',
  code: '<path fill="#e8edf4" d="M4 2h11l5 5v15H4z"/><path fill="#aabbd8" d="M15 2v6h5"/><path d="m9 11-3 3 3 3m6-6 3 3-3 3m-2-7-2 9" fill="none" stroke="#365592"/>',
  shield:
    '<path fill="#7c94bb" d="m12 2 9 4v6q-1 7-9 10Q4 19 3 12V6z"/><path fill="#e2e9f3" d="M12 5v14q6-3 6-8V8z"/><path d="m7 12 3 3 5-6" stroke="#283e68" fill="none"/>',
  network:
    '<path d="M12 8v6M5 18v-5h14v5" fill="none" stroke-width="2"/><path fill="#9caecc" d="M8 2h8v6H8zM1 16h8v6H1zm14 0h8v6h-8z"/><path d="M10 4h4M3 18h4m10 0h4" stroke="white"/>',
  box: '<path fill="#9eabc3" d="m2 7 10-5 10 5v11l-10 5-10-5z"/><path fill="#cbd4e4" d="m2 7 10-5 10 5-10 5z"/><path fill="#7288ac" d="m12 12 10-5v11l-10 5z"/><path d="m7 4 10 5v4" fill="none"/>',
  workflow:
    '<path d="M5 6v10h13m-5-11h5v11" fill="none" stroke-width="1.6"/><path fill="#bccbea" d="M1 2h8v6H1zm12 11h9v7h-9z"/><path fill="#f0c882" d="M12 2h9v6h-9z"/>',
  chip: '<path d="M6 1v4m4-4v4m4-4v4m4-4v4M6 19v4m4-4v4m4-4v4m4-4v4M1 6h4m-4 4h4m-4 4h4m-4 4h4m14-12h4m-4 4h4m-4 4h4m-4 4h4"/><path fill="#8ba0bf" d="M4 4h16v16H4z"/><path fill="#dae2ed" d="M7 7h10v10H7z"/>',
  ai: '<path fill="#acbed9" d="m12 1 9 5v12l-9 5-9-5V6z"/><path d="m7 16 3-8 3 8m-5-3h4m4-5v8" fill="none" stroke="#233f70" stroke-width="1.5"/>',
  plug: '<path fill="#929eb6" d="M6 2h3v6H6zm8 0h3v6h-3z"/><path fill="#c2cfe1" d="M4 8h15v4l-4 4h-2v5H9v-5H8l-4-4z"/>',
  settings:
    '<path fill="#acb6c5" d="m10 2 4 0 1 3 3-1 2 3-2 3 3 1v4l-3 1 1 3-3 2-3-2-2 3-3-1v-3l-4-1 1-4-3-1 1-4 3-1 1-3 3 1z"/><circle cx="12" cy="12" r="3" fill="#eef0f4"/>',
  terminal:
    '<path fill="#bac2ce" d="M1 3h22v17H1z"/><path fill="#273750" d="M3 5h18v12H3z"/><path d="m6 8 3 2-3 3m5 0h5" stroke="#fafbff" fill="none"/>',
  activity:
    '<path fill="#edf1f7" d="M2 4h20v16H2z"/><path d="M3 13h4l2-5 4 9 3-6h5" fill="none" stroke="#476394" stroke-width="1.6"/>',
  clock:
    '<circle cx="12" cy="12" r="9" fill="#dbe3ee"/><path d="M12 5v7l4 3" fill="none" stroke="#344d79" stroke-width="1.7"/>',
  search:
    '<circle cx="10" cy="9" r="6" fill="#c7d8ee"/><circle cx="10" cy="9" r="4" fill="#eef3fa"/><path d="m14 14 7 7" stroke="#52688a" stroke-width="3"/>',
  refresh:
    '<path d="M19 9a7 7 0 0 0-13-1m-1 7a7 7 0 0 0 13 1" fill="none" stroke="#486598" stroke-width="2.5"/><path fill="#486598" d="m15 9 5 1V4zM9 15l-5-1v6z"/>',
  tools:
    '<path fill="#bac4d2" d="m3 3 5 2 2 5 11 9-2 3L8 12l-5-2-2-5 4 3 2-2z"/><path fill="#e4bb76" d="M19 2 14 7l2 2-13 11 2 2L18 11l4-6z"/>',
  database:
    '<path fill="#92a6c8" d="M3 6q9-7 18 0v12q-8 7-18 0z"/><ellipse cx="12" cy="6" rx="9" ry="3.5" fill="#d9e2f0"/><path d="M4 11q8 5 16 0m-16 4q8 5 16 0" fill="none"/>',
  list: '<path fill="#eef0f5" d="M4 2h16v20H4z"/><path d="M7 7h2m2 0h6M7 11h2m2 0h6M7 15h2m2 0h6" stroke="#587099"/>',
  memory:
    '<path fill="#aab7ca" d="M2 7h20v11H2z"/><path d="M5 18v3m4-3v3m4-3v3m4-3v3m3-3v3"/><path fill="#4d607e" d="M5 10h4v5H5zm7 0h6v5h-6z"/>',
  disk: '<path fill="#c3ccda" d="m5 3 13 0 4 12v6H2v-6z"/><path fill="#8da0ba" d="M2 15h20v6H2z"/><path d="M5 18h4m7 0h3" stroke="#e9f0fc"/>',
  git: '<path d="M7 4v15m1-6q9 1 9-8" fill="none" stroke-width="2"/><g fill="#a8bddd"><circle cx="7" cy="4" r="3"/><circle cx="7" cy="19" r="3"/><circle cx="17" cy="5" r="3"/></g>',
  hash: '<path fill="#e2dfd3" d="M2 3h20v18H2z"/><path d="m10 6-3 12m10-12-3 12M6 10h13M5 14h13" stroke="#5d6683" stroke-width="1.6"/>',
  keys: '<path fill="#ead08c" d="M13 3a6 6 0 0 0-6 7L2 16v5h5v-3h3v-3l3-2a5 5 0 1 0 0-10z"/><circle cx="15" cy="7" r="1.8" fill="#f8f3e8"/>',
  info: '<circle cx="12" cy="12" r="9" fill="#718bb0"/><path d="M12 10v7m0-11v2" stroke="#fff" stroke-width="2"/>',
};
const outlines = {
 home:"M3 10 12 3l9 7v11h-7v-7h-4v7H3Z",
 monitor:"M3 4h18v13H3zM8 21h8m-4-4v4",
 folder:"M3 5h7l2 3h9v12H3z",
 code:"M7 6 2 12l5 6m10-12 5 6-5 6m-3-15-4 18",
 shield:"M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM8 12l3 3 5-6",
 workflow:"M3 3h6v6H3zM15 15h6v6h-6zM6 9v6q0 3 3 3h6M9 6h6q3 0 3 3v2",
 chip:"M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3M19 9h3m-3 6h3",
 ai:"M9 6a3 3 0 0 0-5 3 4 4 0 0 0 0 7 4 4 0 0 0 8 1V6a3 3 0 1 0-6 0M15 6a3 3 0 0 1 5 3 4 4 0 0 1 0 7 4 4 0 0 1-8 1V6a3 3 0 1 1 6 0M4 10q4 0 4 4m12-4q-4 0-4 4",
 plug:"m3 21 5-5m-2-5 7 7 4-4q2-2 0-4l-3-3q-2-2-4 0zm8-4 4-4m-1 7 4-4",
 network:"M9 3h6v5H9zM3 16h6v5H3zm12 0h6v5h-6zM12 8v4M6 16v-4h12v4",
 settings:"M3 6h6m4 0h8M3 12h12m4 0h2M3 18h3m4 0h11M9 4h4v4H9zM15 10h4v4h-4zM6 16h4v4H6z",
 terminal:"M2 4h20v16H2zM6 9l3 3-3 3m6 0h5",
 activity:"M2 12h5l3-9 4 18 3-9h5",clock:"M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M12 6v6l4 2",
 search:"M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0m-2 5 6 6",
 refresh:"M20 9a8 8 0 1 0 0 6m0-11v5h-5",
 tools:"M4 21 2 19l9-9a6 6 0 0 1 7-8l-4 4 4 4 4-4a6 6 0 0 1-8 7z",
 database:"M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0",
 list:"M4 6h16M4 12h16M4 18h16",
 memory:"M2 6h20v11H2zM6 10v3m4-3v3m4-3v3m4-3v3M6 17v2m4-2v2m4-2v2m4-2v2",
 disk:"M3 14h18v6H3zm0 0 3-10h12l3 10M6 17h1m3 0h1",
 git:"M6 8a2 2 0 1 0 0-4 2 2 0 0 0 0 4v8a2 2 0 1 0 0 4 2 2 0 0 0 0-4q12 0 12-8a2 2 0 1 0 0-4 2 2 0 0 0 0 4",
 hash:"M10 3 6 21M18 3l-4 18M4 9h17M3 15h17",
 keys:"M11 12a6 6 0 1 1 2 2L6 21H3v-3zM17 7h.5",
 box:"M12 2 3 7v10l9 5 9-5V7zM3 7l9 5 9-5m-9 5v10",
 pin:"m14 3 7 7-3 1-4 5v3l-9-9h3l5-4zM10 14l-7 7",
 info:"M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M12 11v6m0-10v.5"
};
function icon(name, size = 18) {
  return (
    '<svg class="ico" width="' +
    size +
    '" height="' +
    size +
    '" viewBox="0 0 24 24" fill="none" stroke="#3f4c63" stroke-width="1.1" stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true">' +
    '<g class="classic-glyph">'+(drawings[name] || drawings.folder)+'</g><path class="line-glyph" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.7" d="'+(outlines[name] || outlines.folder)+'"/>'+
    "</svg>"
  );
}
