"""Page fonts and base CSS shared by the deck build."""
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=JetBrains+Mono:wght@600'
         '&family=Source+Sans+3:wght@400;600;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=block" rel="stylesheet">')
BASE = """html,body{margin:0;padding:0}*{box-sizing:border-box}
section{position:relative;width:1920px;height:1080px;overflow:hidden}
@page{size:1920px 1080px;margin:0}.pg{break-after:page;width:1920px;height:1080px;overflow:hidden}"""
