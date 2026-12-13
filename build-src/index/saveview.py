# Save-your-view flow (13 Dec 2026): the invite below the Index table and the personal results page.
# Backend: Convex deployment calm-hare-950 (views.ts: save, get, compare). Never returns emails.
def saveview_invite():
    return ('<section class="nci-save" id="nci-save" aria-labelledby="sv-h" hidden>'
      '<div class="sv-tease"><p class="sv-k small">Your View</p>'
      '<h2 id="sv-h">Your Weights Put <span id="sv-top"></span> on Top</h2>'
      '<p class="sv-vs" id="sv-vs"></p><ul class="sv-shifts" id="sv-shifts" aria-label="Biggest changes from the default"></ul>'
      '<div class="sv-top5"><div><h3>Your Top Five</h3><ol id="sv-l-mine"></ol></div><div><h3>Default Top Five</h3><ol id="sv-l-base"></ol></div></div></div>'
      '<form class="sv-form" id="sv-form" novalidate><h3>Save Your View and See How You Compare</h3>'
      '<div class="sv-f"><label for="sv-name">Name</label><input type="text" id="sv-name" name="name" autocomplete="given-name" maxlength="60" required></div>'
      '<div class="sv-f"><label for="sv-email">Email</label><input type="email" id="sv-email" name="email" autocomplete="email" maxlength="120" required></div>'
      '<button type="submit" class="btn" id="sv-go">Save Your View and See How You Compare</button>'
      '<p class="sv-err small" id="sv-err" role="alert"></p>'
      '<p class="small sv-fine">I keep your name, email and weights so you get a personal link. Only your first name shows on that page. Research, not legal advice.</p></form></section>')

def saveview_page(page, js, OUT):
    import json as _j
    _order=[t[0] for t in js['tg']]
    g=sorted([dict(k=x['k'],n=x['n'],t=x['t']) for x in js['g']],key=lambda x:_order.index(x['t']))  # grouped in the table's order: Given, Infrastructure, Community, Entrepreneurship, Policy Lever
    sl={c['n']:c['s'] for c in js['c']}
    body=('<section class="nci-how sv-page"><p class="small"><a href="../">Nomad Countries Index</a></p>'
      '<h1 id="sv-title">Your View</h1><p class="sv-sub" id="sv-sub"></p>'
      '<div id="sv-body"><p class="sv-note">Loading your view\u2026</p></div>'
      '<p class="small"><strong>Research, not legal, tax or immigration advice.</strong></p></section>')
    page('index/my-view/','Your View · Nomad Countries Index · Remote Commons',
      'A saved view of the Nomad Countries Index: the weights, how they differ from the defaults and from other people, and the top countries.',
      body,'index/',head='<link rel="stylesheet" href="../../assets/index.css?v='+INDEX_ASSET_V['index.css']+'">',
      extra='<script>window.NCIV='+_j.dumps(dict(g=g,slugs=sl),ensure_ascii=False,separators=(',',':'))+'</script><script src="../../assets/myview.js?v='+INDEX_ASSET_V['nci.js']+'" defer></script>')
