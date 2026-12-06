import json,urllib.request,urllib.parse,ssl,os
UA={'User-Agent':'ArabicStylometrics/0.1 (research; contact via github Sentoss)'}
def api(**p):
    p['format']='json'
    u='https://ar.wikisource.org/w/api.php?'+urllib.parse.urlencode(p)
    req=urllib.request.Request(u,headers=UA)
    return json.load(urllib.request.urlopen(req,timeout=90))
