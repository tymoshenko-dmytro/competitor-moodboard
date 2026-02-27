#!/usr/bin/env python3
"""
check_urls.py — 137 URLs across 12 companies.
Usage: python3 check_urls.py [-o report.txt] [--workers N]
"""
import sys, argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
try:
    import requests
except ImportError:
    print("pip3 install requests"); sys.exit(1)
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36", "Accept": "text/html,*/*;q=0.8"}
TIMEOUT = 15
URLS = [
    # ── Deepgram ──
    ('Deepgram', 'Main', 'https://deepgram.com', 'Main landing — Voice AI platform for developers'),
    ('Deepgram', 'Pricing', 'https://deepgram.com/pricing', 'Pricing tiers for STT / TTS API'),
    ('Deepgram', 'API Docs', 'https://developers.deepgram.com', 'Developer documentation portal'),
    ('Deepgram', 'Resource Hub', 'https://deepgram.com/learn', 'Learn hub — webinars, guides, case studies'),
    ('Deepgram', 'Solution Page', 'https://deepgram.com/solutions/conversational-ai', 'Solution: Conversational AI & voicebots'),
    ('Deepgram', 'Solution Page', 'https://deepgram.com/solutions/contact-centers', 'Solution: Contact Centers & CCaaS'),
    ('Deepgram', 'Product Page', 'https://deepgram.com/product/voice-agent-api', 'Voice Agent API — real-time conversational agents'),
    ('Deepgram', 'Webinar', 'https://offers.deepgram.com/build-enterprise-ready-voice-ai-with-aura-2-webinar', 'Webinar: Build enterprise voice AI with Aura-2'),
    ('Deepgram', 'Webinar', 'https://offers.deepgram.com/learn-with-deepgram-webinar-series-deepgram-101', 'Webinar: Deepgram 101 — intro to the platform'),
    ('Deepgram', 'Webinar On-Demand', 'https://offers.deepgram.com/learn-with-deepgram-webinar-series-deepgram-101-on-demand', 'On-demand: Deepgram 101'),
    ('Deepgram', 'Webinar On-Demand', 'https://offers.deepgram.com/deep-dive-into-deepgram-webinar', 'On-demand: Deep Dive into Deepgram'),
    ('Deepgram', 'Webinar On-Demand', 'https://offers.deepgram.com/product-showcase-nova-2-on-demand', 'Product Showcase: Nova-2 model'),
    ('Deepgram', 'Webinar On-Demand', 'https://offers.deepgram.com/head-to-head-dg-vs-amazon-webinar-on-demand', 'On-demand: Deepgram vs Amazon Transcribe'),
    ('Deepgram', 'Webinar On-Demand', 'https://offers.deepgram.com/what-makes-a-great-conversational-ai-experience-webinar-on-demand', 'On-demand: What makes great conversational AI?'),
    ('Deepgram', 'Use Case Page', 'https://deepgram.com/learn/enterprise-voice-ai-use-cases', 'Enterprise Voice AI use cases deep dive'),
    ('Deepgram', 'Blog Post', 'https://deepgram.com/learn/five-use-cases-for-voice-ai-agents-for-business-part-1', '5 use cases for voice AI agents for business'),
    ('Deepgram', 'Blog Post', 'https://deepgram.com/learn/deepgram-accelerates-into-2025', 'Deepgram 2025 momentum update'),
    ('Deepgram', 'Customer Story', 'https://deepgram.com/customers/nasa', 'NASA customer case study'),
    ('Deepgram', 'Customer Story', 'https://deepgram.com/learn/case-study/updateai', 'UpdateAI case study'),
    ('Deepgram', 'Blog Post', 'https://deepgram.com/learn/aws-and-deepgram-the-foundation-that-makes-voice-ai-scale', 'AWS + Deepgram: scaling voice AI'),

    # ── ElevenLabs ──
    ('ElevenLabs', 'Main', 'https://elevenlabs.io', 'Main landing — AI audio platform'),
    ('ElevenLabs', 'Pricing', 'https://elevenlabs.io/pricing', 'Subscription and API pricing'),
    ('ElevenLabs', 'Blog', 'https://elevenlabs.io/blog', 'Blog hub'),
    ('ElevenLabs', 'Use Cases', 'https://elevenlabs.io/use-cases', 'Use cases overview'),
    ('ElevenLabs', 'Webinar Hub', 'https://elevenlabs.io/webinars', 'Webinar library'),
    ('ElevenLabs', 'Webinar', 'https://elevenlabs.io/webinars/elevenlabs-conversational-ai-webinar', 'Webinar: Conversational AI with ElevenLabs'),
    ('ElevenLabs', 'Webinar', 'https://elevenlabs.io/webinars/dubbing-studio-with-elevenlabs', 'Webinar: Dubbing Studio walkthrough'),
    ('ElevenLabs', 'Webinar', 'https://elevenlabs.io/webinars/getting-started-with-elevenlabs', 'Webinar: Getting Started with ElevenLabs'),
    ('ElevenLabs', 'Demo / Event', 'https://demoday.elevenlabs.io/', 'ElevenLabs Startup Demo Day'),
    ('ElevenLabs', 'Product Page', 'https://elevenlabs.io/dubbing', 'AI Dubbing product page'),
    ('ElevenLabs', 'API Docs', 'https://elevenlabs.io/docs/api-reference/introduction', 'API reference documentation'),
    ('ElevenLabs', 'Product Page', 'https://elevenlabs.io/agents/enterprise-conversational-ai', 'Enterprise Conversational AI agents'),
    ('ElevenLabs', 'Blog Post', 'https://elevenlabs.io/blog/eleven-v3', 'Eleven v3 model launch post'),
    ('ElevenLabs', 'Webinar Recap', 'https://elevenlabs.io/blog/webinar-recap-the-future-of-ai-agents-for-retailers-and-marketplaces', 'Webinar recap: AI agents for retail'),
    ('ElevenLabs', 'Blog Post', 'https://elevenlabs.io/blog/elevenlabs-alternatives', 'ElevenLabs alternatives comparison'),

    # ── Gladia ──
    ('Gladia', 'Main', 'https://gladia.io', 'Main landing — Speech AI API'),
    ('Gladia', 'Pricing', 'https://gladia.io/pricing', 'API pricing page'),
    ('Gladia', 'API Docs', 'https://docs.gladia.io', 'Developer documentation'),
    ('Gladia', 'Blog', 'https://gladia.io/blog', 'Blog hub'),
    ('Gladia', 'Resource Library', 'https://gladia.io/library', 'Webinars, eBooks, and case studies library'),
    ('Gladia', 'Demo Request', 'https://www.gladia.io/demo-request', 'Book a personalized demo'),
    ('Gladia', 'Product Page', 'https://www.gladia.io/product/real-time', 'Product: Real-Time Transcription API'),
    ('Gladia', 'Use Case Page', 'https://gladia.io/use-cases/customer-experience', 'Use case: Customer Experience'),
    ('Gladia', 'Use Case Page', 'https://gladia.io/use-cases/sales-enablement', 'Use case: Sales Enablement'),
    ('Gladia', 'Use Case Page', 'https://gladia.io/use-cases/meeting-assistants', 'Use case: Meeting Assistants'),
    ('Gladia', 'Blog Post', 'https://gladia.io/blog/building-better-voice-agents-thoughtly', 'Building voice agents with Thoughtly (recap)'),
    ('Gladia', 'Blog Post', 'https://gladia.io/blog/best-speech-to-text-apis-in-2025', 'Best STT APIs in 2025'),

    # ── AssemblyAI ──
    ('AssemblyAI', 'Main', 'https://assemblyai.com', 'Main landing — Speech AI API'),
    ('AssemblyAI', 'Pricing', 'https://assemblyai.com/pricing', 'API pricing and plans'),
    ('AssemblyAI', 'Products Overview', 'https://www.assemblyai.com/products', 'All products overview'),
    ('AssemblyAI', 'Product Page', 'https://www.assemblyai.com/products/speech-to-text', 'Product: Speech-to-Text API'),
    ('AssemblyAI', 'API Docs', 'https://assemblyai.com/docs', 'Developer documentation'),
    ('AssemblyAI', 'Demo / Playground', 'https://www.assemblyai.com/playground', 'No-code playground for STT & audio intelligence'),
    ('AssemblyAI', 'Events', 'https://www.assemblyai.com/topic/events', 'Events and hackathon listing'),
    ('AssemblyAI', 'Blog', 'https://assemblyai.com/blog', 'Blog hub'),
    ('AssemblyAI', 'Resource Collection', 'https://assemblyai.com/collection/build-and-learn', 'Build & Learn resource collection'),
    ('AssemblyAI', 'Use Case Blog', 'https://assemblyai.com/blog/speech-to-text-use-cases', 'Speech-to-text use cases overview'),
    ('AssemblyAI', 'Use Case Blog', 'https://assemblyai.com/blog/build-new-products-with-speech-ai-use-cases', 'Build products with Speech AI'),
    ('AssemblyAI', 'Blog Post', 'https://assemblyai.com/blog/assemblyai-october-2025-releases', 'October 2025 product releases'),
    ('AssemblyAI', 'Blog Post', 'https://assemblyai.com/blog/new-2025-insights-report-state-of-conversation-intelligence', '2025 State of Conversation Intelligence Report'),
    ('AssemblyAI', 'Use Case Blog', 'https://assemblyai.com/blog/speech-ai-for-sales-intelligence-platforms-how-to-use-ai', 'Speech AI for sales intelligence platforms'),

    # ── Speechmatics ──
    ('Speechmatics', 'Main', 'https://speechmatics.com', 'Main landing — Enterprise ASR'),
    ('Speechmatics', 'Pricing', 'https://speechmatics.com/pricing', 'Pricing page'),
    ('Speechmatics', 'Product Page', 'https://speechmatics.com/flow', 'Flow — real-time spoken language understanding'),
    ('Speechmatics', 'Product Page', 'https://www.speechmatics.com/product/audio-events', 'Product: Audio Events — non-speech sound detection'),
    ('Speechmatics', 'Research', 'https://www.speechmatics.com/research', 'Research & Innovation hub'),
    ('Speechmatics', 'Events Hub', 'https://www.speechmatics.com/company/events', 'All events listing'),
    ('Speechmatics', 'Webinar', 'https://www.speechmatics.com/company/events/discover-our-new-product-features', 'Webinar: Discover our new product features'),
    ('Speechmatics', 'Blog', 'https://speechmatics.com/company/articles-and-news/articles', 'Articles and news hub'),
    ('Speechmatics', 'Customer Stories', 'https://speechmatics.com/product/case-studies', 'Case studies listing'),
    ('Speechmatics', 'Use Case Page', 'https://speechmatics.com/use-cases/ai-voice-agents', 'Use case: AI Voice Agents'),
    ('Speechmatics', 'Blog Post', 'https://speechmatics.com/company/articles-and-news/voice-ai-in-2025-7-real-world-enterprise-use-cases-you-can-deploy-now', '7 enterprise voice AI use cases for 2025'),

    # ── Wordly ──
    ('Wordly', 'Main', 'https://wordly.ai', 'Main landing — AI event translation'),
    ('Wordly', 'Pricing', 'https://wordly.ai/pricing', 'Pricing and plans'),
    ('Wordly', 'Blog', 'https://wordly.ai/blog', 'Blog hub'),
    ('Wordly', 'Resources', 'https://wordly.ai/resources', 'Resources library'),
    ('Wordly', 'Videos', 'https://www.wordly.ai/resources/videos', 'Video resources and demos'),
    ('Wordly', 'Product Page', 'https://wordly.ai/real-time-translation', 'Real-time translation feature page'),
    ('Wordly', 'Product Page', 'https://wordly.ai/live-translation', 'Live translation product page'),
    ('Wordly', 'Product Page', 'https://wordly.ai/wordly-platform', 'Wordly Platform overview'),
    ('Wordly', 'Blog Post', 'https://wordly.ai/blog/wordly-5-million-users-inc-5000', 'Wordly reaches 5M users + Inc 5000'),
    ('Wordly', 'Blog Post', 'https://wordly.ai/blog/enterprise-translation-management', 'Enterprise translation management guide'),
    ('Wordly', 'Blog Post', 'https://wordly.ai/blog/trusted-ai-translation', 'Trusted AI translation best practices'),
    ('Wordly', 'Blog Post', 'https://www.wordly.ai/blog/wordly-live-translation-mpi-gmid-2025', 'Wordly powers Global Meetings Industry Day 2025'),
    ('Wordly', 'Event Coverage', 'https://www.wordly.ai/blog/voice-translator-app-cmee-2025', 'Voice translator at CMEE 2025 event'),
    ('Wordly', 'Product Update', 'https://www.wordly.ai/blog/wordly-ai-translation-march-2025-update', 'March 2025 product updates'),

    # ── KUDO ──
    ('KUDO', 'Main', 'https://kudo.ai', 'Main landing — Multilingual meeting platform'),
    ('KUDO', 'Pricing', 'https://kudo.ai/pricing-plans-and-features/', 'Pricing plans and features'),
    ('KUDO', 'Solution Page', 'https://kudo.ai/solutions/live-speech-translation-online-meeting-platform/', 'Solution: Live Speech Translation for meetings'),
    ('KUDO', 'Product Page', 'https://kudo.ai/solutions/kudo-ai-speech-translator/', 'Product: KUDO AI Speech Translator (60+ languages)'),
    ('KUDO', 'Webinar', 'https://pages.kudo.ai/interpreter-event', 'Webinar: Hands-on test-drive for interpreters'),
    ('KUDO', 'Newsroom', 'https://kudo.ai/newsroom/', 'Press releases and news hub'),
    ('KUDO', 'Press Release', 'https://kudo.ai/newsroom/press-release/kudo-ai-voice-upgrade-2025/', 'Press release: KUDO upgrades AI voices 2025'),
    ('KUDO', 'Press Release', 'https://kudo.ai/newsroom/press-release/new-languages-conversational-ai-translation-and-integration-of-llm-kudo-2024-product-updates/', '2024 updates: new languages + LLM integration'),
    ('KUDO', 'Partner Page', 'https://kudo.ai/become-an-interpreter/', 'Become a KUDO interpreter — partner funnel'),

    # ── Interprefy ──
    ('Interprefy', 'Main', 'https://interprefy.com', 'Main landing — Remote simultaneous interpreting'),
    ('Interprefy', 'Pricing', 'https://interprefy.com/pricing', 'Pricing page'),
    ('Interprefy', 'Use Cases', 'https://interprefy.com/solutions/use-cases', 'Solutions and use cases overview'),
    ('Interprefy', 'Use Case Page', 'https://www.interprefy.com/solutions/use-cases/webinars-and-online-events', 'Use case: Multilingual Webinars & Online Events'),
    ('Interprefy', 'Customer Stories', 'https://interprefy.com/customer-stories', 'Customer stories listing'),
    ('Interprefy', 'Customer Story', 'https://www.interprefy.com/customer-stories/dlc-events-enhances-emt-global-meeting-2024-with-interprefy-ai', 'Case study: EMT Global Meeting 2024 with AI'),
    ('Interprefy', 'Integration Page', 'https://www.interprefy.com/solutions/integrations/on24', 'Integration: Make ON24 webinars multilingual'),
    ('Interprefy', 'Resources', 'https://interprefy.com/resources', 'Resources hub'),
    ('Interprefy', 'Webinar Library', 'https://www.interprefy.com/resources/webinars-and-ebooks', 'Webinars and eBooks library'),
    ('Interprefy', 'Webinar', 'https://www.interprefy.com/interprefy-ai-1year-anniversary', 'On-demand webinar: Interprefy AI 1-year anniversary'),
    ('Interprefy', 'News', 'https://interprefy.com/resources/press/companynews/interprefy-recognised-by-slator-among-top-language-ai-use-cases-in-2025', 'Slator: top language AI use cases 2025'),
    ('Interprefy', 'Blog Post', 'https://interprefy.com/resources/blog/a-decade-of-innovation-how-interprefy-shaped-global-communication-in-2025', '10 years of innovation — 2025 review'),
    ('Interprefy', 'Product Page', 'https://www.interprefy.com/solutions/event-ai-speech-translator', 'AI Speech Translator — real-time live translation for enterprise events'),
    ('Interprefy', 'Product Page', 'https://www.interprefy.com/interprefy-agent', 'Interprefy Agent — automated AI translation connector for online meetings'),

    # ── Rask.ai ──
    ('Rask.ai', 'Main', 'https://rask.ai', 'Main landing — AI video dubbing and localization'),
    ('Rask.ai', 'Pricing', 'https://rask.ai/pricing', 'Pricing page'),
    ('Rask.ai', 'Blog', 'https://rask.ai/blog', 'Blog hub'),
    ('Rask.ai', 'Customer Stories', 'https://rask.ai/customer-stories', 'Customer stories listing'),
    ('Rask.ai', 'Solution Page', 'https://www.rask.ai/localization-agencies', 'Solution: AI dubbing for localization agencies'),
    ('Rask.ai', 'Enterprise', 'https://www.rask.ai/enterprise', 'Enterprise page — custom plans & solutions'),
    ('Rask.ai', 'Webinar Recap', 'https://www.rask.ai/blog/webinar-recap-key-insights-on-youtube-localization-and-monetization', 'Webinar recap: YouTube localization & monetization'),
    ('Rask.ai', 'Webinar Recap', 'https://www.rask.ai/blog/webinar-recap-content-localization-for-business-in-2024', 'Webinar recap: Content localization for business 2024'),
    ('Rask.ai', 'Blog Post', 'https://rask.ai/blog/how-rask-ai-platform-assists-founders-to-grow-their-business', 'How Rask AI helps founders grow their business'),
    ('Rask.ai', 'Customer Story', 'https://rask.ai/customer-stories', 'Customer stories hub'),

    # ── Deepdub ──
    ('Deepdub', 'Main', 'https://deepdub.ai', 'Main landing — AI dubbing for content creators'),
    ('Deepdub', 'Customer Stories', 'https://deepdub.ai/case-studies', 'Case studies listing'),
    ('Deepdub', 'Solution Page', 'https://deepdub.ai/solution/media-entertainment', 'Solution: Media & Entertainment'),
    ('Deepdub', 'Events Hub', 'https://deepdub.ai/events', 'Events and conferences listing'),
    ('Deepdub', 'Press / News', 'https://deepdub.ai/press-release-and-news', 'Press releases and company news'),

    # ── Camb.ai ──
    ('Camb.ai', 'Main', 'https://camb.ai', 'Main landing — AI dubbing platform'),
    ('Camb.ai', 'Pricing', 'https://camb.ai/pricing', 'Pricing and plans'),
    ('Camb.ai', 'API Docs', 'https://docs.camb.ai', 'Developer documentation'),
    ('Camb.ai', 'Blog Post', 'https://camb.ai/blog-post/rask-ai-alternatives', 'Rask AI alternatives comparison'),

    # ── Azure Speech ──
    ('Azure Speech', 'Main', 'https://azure.microsoft.com/en-us/products/ai-services/ai-speech', 'Azure AI Speech product page'),
    ('Azure Speech', 'Pricing', 'https://azure.microsoft.com/en-us/pricing/details/cognitive-services/speech-services/', 'Pricing for Speech Services'),
    ('Azure Speech', 'Product Page', 'https://azure.microsoft.com/en-us/products/cognitive-services/speech-translation', 'Product: Speech Translation'),
    ('Azure Speech', 'Customer Stories', 'https://azure.microsoft.com/en-us/resources/customer-stories/', 'Customer stories and case studies'),
    ('Azure Speech', 'API Docs', 'https://learn.microsoft.com/en-us/azure/ai-services/speech-service/overview', 'Azure Speech Service overview (MS Learn)'),
    ('Azure Speech', 'API Docs', 'https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-to-text', 'Speech-to-Text documentation (MS Learn)'),
    ('Azure Speech', 'Blog Post', 'https://azure.microsoft.com/en-us/blog/improve-speechtotext-accuracy-with-azure-custom-speech/', 'Improve STT accuracy with Custom Speech'),
    ('Azure Speech', 'Blog Post', 'https://azure.microsoft.com/en-us/blog/from-idea-to-impact-real-world-success-stories-of-building-intelligent-apps-with-azure/', 'Real-world Azure intelligent app success stories'),
    ('Azure Speech', 'Blog Post', 'https://azure.microsoft.com/en-us/blog/from-teams-to-powerpoint-10-ways-azure-ai-enhances-the-microsoft-apps-we-use-everyday/', '10 ways Azure AI enhances Microsoft 365 apps'),
]

def check_url(e):
    co,typ,url,desc = e
    try:
        r = requests.head(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)
        if r.status_code == 405:
            r = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True, stream=True); r.close()
        return (co,typ,url,desc,r.status_code,None)
    except Exception as ex:
        return (co,typ,url,desc,None,str(ex)[:80])

def main():
    p = argparse.ArgumentParser()
    p.add_argument("-o","--output"); p.add_argument("--workers",type=int,default=12)
    args = p.parse_args()
    out = []; log = lambda s="": (print(s), out.append(s))
    log(f"Checking {len(URLS)} URLs..."); log()
    results = {}
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = {ex.submit(check_url,e):e for e in URLS}
        for fut in as_completed(futures):
            co,typ,url,desc,code,err = fut.result()
            results.setdefault(co,[]).append((typ,url,desc,code,err))
            print(f"  {'✓' if code and 200<=code<400 else '✗'} [{co}] {typ}: {f'HTTP {code}' if code else f'ERR: {err}'}", flush=True)
    log(); log("="*70); log("RESULTS BY COMPANY"); log("="*70)
    ok_tot=prob_tot=0; problems=[]
    for co in sorted(results):
        ents=results[co]; ok=sum(1 for _,_,_,c,_ in ents if c and 200<=c<400)
        ok_tot+=ok; prob_tot+=len(ents)-ok
        log(f"\n── {co} ({ok}/{len(ents)} OK) ──")
        for typ,url,desc,code,err in sorted(ents,key=lambda x:x[0]):
            if code and 200<=code<400: log(f"  ✓ {typ:25s}  HTTP {code}")
            else:
                log(f"  ✗ {typ:25s}  {f'HTTP {code}' if code else f'ERR: {err}'}"); log(f"    {url}"); problems.append((co,typ,url,code,err))
    log(); log("="*70)
    log(f"SUMMARY: {ok_tot+prob_tot} total, {ok_tot} OK/Redirect, {prob_tot} Problems")
    log("="*70)
    if problems:
        log(f"\n{len(problems)} PROBLEM URLs:")
        for co,typ,url,code,err in problems: log(f"  [{co}] {typ}: {f'HTTP {code}' if code else 'ERR'}"); log(f"    {url}")
    else: log("\n✓ All URLs reachable!")
    if args.output:
        open(args.output,"w").write("\n".join(out)); print(f"\nSaved to: {args.output}")
if __name__=="__main__": main()
