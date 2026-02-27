"""
Competitor Moodboard — Full-Page Screenshot Generator
======================================================
Uses ScreenshotOne API for all pages — handles Cloudflare, JS-heavy sites,
and everything else without any local browser setup.

RUN:
  python3 take_screenshots.py

RESUMABLE: already-captured pages are skipped automatically.
Re-run any time to fill in gaps.
"""

import re
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.request
import urllib.parse

SCREENSHOTONE_KEY = 'lyi4VT2A-EtflQ'

# ── Page list (mirrors competitive_board.html) ────────────────────────────────
PAGES = [
    # Deepgram
    ['Deepgram','api','Main','https://deepgram.com'],
    ['Deepgram','api','Pricing','https://deepgram.com/pricing'],
    ['Deepgram','api','API Docs','https://developers.deepgram.com'],
    ['Deepgram','api','Resource Hub','https://deepgram.com/learn'],
    ['Deepgram','api','Solution Page','https://deepgram.com/solutions/conversational-ai'],
    ['Deepgram','api','Solution Page','https://deepgram.com/solutions/contact-centers'],
    ['Deepgram','api','Product Page','https://deepgram.com/product/voice-agent-api'],
    ['Deepgram','api','Webinar','https://offers.deepgram.com/build-enterprise-ready-voice-ai-with-aura-2-webinar'],
    ['Deepgram','api','Webinar','https://offers.deepgram.com/learn-with-deepgram-webinar-series-deepgram-101'],
    ['Deepgram','api','Webinar On-Demand','https://offers.deepgram.com/learn-with-deepgram-webinar-series-deepgram-101-on-demand'],
    ['Deepgram','api','Webinar On-Demand','https://offers.deepgram.com/deep-dive-into-deepgram-webinar'],
    ['Deepgram','api','Webinar On-Demand','https://offers.deepgram.com/product-showcase-nova-2-on-demand'],
    ['Deepgram','api','Webinar On-Demand','https://offers.deepgram.com/head-to-head-dg-vs-amazon-webinar-on-demand'],
    ['Deepgram','api','Webinar On-Demand','https://offers.deepgram.com/what-makes-a-great-conversational-ai-experience-webinar-on-demand'],
    ['Deepgram','api','Use Case Page','https://deepgram.com/learn/enterprise-voice-ai-use-cases'],
    ['Deepgram','api','Blog Post','https://deepgram.com/learn/five-use-cases-for-voice-ai-agents-for-business-part-1'],
    ['Deepgram','api','Blog Post','https://deepgram.com/learn/deepgram-accelerates-into-2025'],
    ['Deepgram','api','Customer Story','https://deepgram.com/customers/nasa'],
    ['Deepgram','api','Customer Story','https://deepgram.com/learn/case-study/updateai'],
    ['Deepgram','api','Blog Post','https://deepgram.com/learn/aws-and-deepgram-the-foundation-that-makes-voice-ai-scale'],

    # ElevenLabs
    ['ElevenLabs','dubbing','Main','https://elevenlabs.io'],
    ['ElevenLabs','dubbing','Pricing','https://elevenlabs.io/pricing'],
    ['ElevenLabs','dubbing','Blog','https://elevenlabs.io/blog'],
    ['ElevenLabs','dubbing','Use Cases','https://elevenlabs.io/use-cases'],
    ['ElevenLabs','dubbing','Webinar Hub','https://elevenlabs.io/webinars'],
    ['ElevenLabs','dubbing','Webinar','https://elevenlabs.io/webinars/elevenlabs-conversational-ai-webinar'],
    ['ElevenLabs','dubbing','Webinar','https://elevenlabs.io/webinars/dubbing-studio-with-elevenlabs'],
    ['ElevenLabs','dubbing','Webinar','https://elevenlabs.io/webinars/getting-started-with-elevenlabs'],
    ['ElevenLabs','dubbing','Demo / Event','https://demoday.elevenlabs.io/'],
    ['ElevenLabs','dubbing','Product Page','https://elevenlabs.io/dubbing'],
    ['ElevenLabs','dubbing','API Docs','https://elevenlabs.io/docs/api-reference/introduction'],
    ['ElevenLabs','dubbing','Product Page','https://elevenlabs.io/agents/enterprise-conversational-ai'],
    ['ElevenLabs','dubbing','Blog Post','https://elevenlabs.io/blog/eleven-v3'],
    ['ElevenLabs','dubbing','Webinar Recap','https://elevenlabs.io/blog/webinar-recap-the-future-of-ai-agents-for-retailers-and-marketplaces'],
    ['ElevenLabs','dubbing','Blog Post','https://elevenlabs.io/blog/elevenlabs-alternatives'],

    # Gladia
    ['Gladia','api','Main','https://gladia.io'],
    ['Gladia','api','Pricing','https://gladia.io/pricing'],
    ['Gladia','api','API Docs','https://docs.gladia.io'],
    ['Gladia','api','Blog','https://gladia.io/blog'],
    ['Gladia','api','Resource Library','https://gladia.io/library'],
    ['Gladia','api','Demo Request','https://www.gladia.io/demo-request'],
    ['Gladia','api','Product Page','https://www.gladia.io/product/real-time'],
    ['Gladia','api','Use Case Page','https://gladia.io/use-cases/customer-experience'],
    ['Gladia','api','Use Case Page','https://gladia.io/use-cases/sales-enablement'],
    ['Gladia','api','Use Case Page','https://gladia.io/use-cases/meeting-assistants'],
    ['Gladia','api','Blog Post','https://gladia.io/blog/building-better-voice-agents-thoughtly'],
    ['Gladia','api','Blog Post','https://gladia.io/blog/best-speech-to-text-apis-in-2025'],

    # AssemblyAI
    ['AssemblyAI','api','Main','https://assemblyai.com'],
    ['AssemblyAI','api','Pricing','https://assemblyai.com/pricing'],
    ['AssemblyAI','api','Products Overview','https://www.assemblyai.com/products'],
    ['AssemblyAI','api','Product Page','https://www.assemblyai.com/products/speech-to-text'],
    ['AssemblyAI','api','API Docs','https://assemblyai.com/docs'],
    ['AssemblyAI','api','Demo / Playground','https://www.assemblyai.com/playground'],
    ['AssemblyAI','api','Events','https://www.assemblyai.com/topic/events'],
    ['AssemblyAI','api','Blog','https://assemblyai.com/blog'],
    ['AssemblyAI','api','Resource Collection','https://assemblyai.com/collection/build-and-learn'],
    ['AssemblyAI','api','Use Case Blog','https://assemblyai.com/blog/speech-to-text-use-cases'],
    ['AssemblyAI','api','Use Case Blog','https://assemblyai.com/blog/build-new-products-with-speech-ai-use-cases'],
    ['AssemblyAI','api','Blog Post','https://assemblyai.com/blog/assemblyai-october-2025-releases'],
    ['AssemblyAI','api','Blog Post','https://assemblyai.com/blog/new-2025-insights-report-state-of-conversation-intelligence'],
    ['AssemblyAI','api','Use Case Blog','https://assemblyai.com/blog/speech-ai-for-sales-intelligence-platforms-how-to-use-ai'],

    # Speechmatics
    ['Speechmatics','api','Main','https://speechmatics.com'],
    ['Speechmatics','api','Pricing','https://speechmatics.com/pricing'],
    ['Speechmatics','api','Product Page','https://speechmatics.com/flow'],
    ['Speechmatics','api','Product Page','https://www.speechmatics.com/product/audio-events'],
    ['Speechmatics','api','Research','https://www.speechmatics.com/research'],
    ['Speechmatics','api','Events Hub','https://www.speechmatics.com/company/events'],
    ['Speechmatics','api','Webinar','https://www.speechmatics.com/company/events/discover-our-new-product-features'],
    ['Speechmatics','api','Blog','https://speechmatics.com/company/articles-and-news/articles'],
    ['Speechmatics','api','Customer Stories','https://speechmatics.com/product/case-studies'],
    ['Speechmatics','api','Use Case Page','https://speechmatics.com/use-cases/ai-voice-agents'],
    ['Speechmatics','api','Blog Post','https://speechmatics.com/company/articles-and-news/voice-ai-in-2025-7-real-world-enterprise-use-cases-you-can-deploy-now'],

    # Wordly
    ['Wordly','live','Main','https://wordly.ai'],
    ['Wordly','live','Pricing','https://wordly.ai/pricing'],
    ['Wordly','live','Blog','https://wordly.ai/blog'],
    ['Wordly','live','Resources','https://wordly.ai/resources'],
    ['Wordly','live','Videos','https://www.wordly.ai/resources/videos'],
    ['Wordly','live','Product Page','https://wordly.ai/real-time-translation'],
    ['Wordly','live','Product Page','https://wordly.ai/live-translation'],
    ['Wordly','live','Product Page','https://wordly.ai/wordly-platform'],
    ['Wordly','live','Blog Post','https://wordly.ai/blog/wordly-5-million-users-inc-5000'],
    ['Wordly','live','Blog Post','https://wordly.ai/blog/enterprise-translation-management'],
    ['Wordly','live','Blog Post','https://wordly.ai/blog/trusted-ai-translation'],
    ['Wordly','live','Blog Post','https://www.wordly.ai/blog/wordly-live-translation-mpi-gmid-2025'],
    ['Wordly','live','Event Coverage','https://www.wordly.ai/blog/voice-translator-app-cmee-2025'],
    ['Wordly','live','Product Update','https://www.wordly.ai/blog/wordly-ai-translation-march-2025-update'],

    # KUDO
    ['KUDO','live','Main','https://kudo.ai'],
    ['KUDO','live','Pricing','https://kudo.ai/pricing-plans-and-features/'],
    ['KUDO','live','Solution Page','https://kudo.ai/solutions/live-speech-translation-online-meeting-platform/'],
    ['KUDO','live','Product Page','https://kudo.ai/solutions/kudo-ai-speech-translator/'],
    ['KUDO','live','Webinar','https://pages.kudo.ai/interpreter-event'],
    ['KUDO','live','Newsroom','https://kudo.ai/newsroom/'],
    ['KUDO','live','Press Release','https://kudo.ai/newsroom/press-release/kudo-ai-voice-upgrade-2025/'],
    ['KUDO','live','Press Release','https://kudo.ai/newsroom/press-release/new-languages-conversational-ai-translation-and-integration-of-llm-kudo-2024-product-updates/'],
    ['KUDO','live','Partner Page','https://kudo.ai/become-an-interpreter/'],

    # Interprefy
    ['Interprefy','live','Main','https://interprefy.com'],
    ['Interprefy','live','Pricing','https://interprefy.com/pricing'],
    ['Interprefy','live','Use Cases','https://interprefy.com/solutions/use-cases'],
    ['Interprefy','live','Use Case Page','https://www.interprefy.com/solutions/use-cases/webinars-and-online-events'],
    ['Interprefy','live','Customer Stories','https://interprefy.com/customer-stories'],
    ['Interprefy','live','Customer Story','https://www.interprefy.com/customer-stories/dlc-events-enhances-emt-global-meeting-2024-with-interprefy-ai'],
    ['Interprefy','live','Integration Page','https://www.interprefy.com/solutions/integrations/on24'],
    ['Interprefy','live','Resources','https://interprefy.com/resources'],
    ['Interprefy','live','Webinar Library','https://www.interprefy.com/resources/webinars-and-ebooks'],
    ['Interprefy','live','Webinar','https://www.interprefy.com/interprefy-ai-1year-anniversary'],
    ['Interprefy','live','News','https://interprefy.com/resources/press/companynews/interprefy-recognised-by-slator-among-top-language-ai-use-cases-in-2025'],
    ['Interprefy','live','Blog Post','https://interprefy.com/resources/blog/a-decade-of-innovation-how-interprefy-shaped-global-communication-in-2025'],
    ['Interprefy','live','Product Page','https://www.interprefy.com/solutions/event-ai-speech-translator'],
    ['Interprefy','live','Product Page','https://www.interprefy.com/interprefy-agent'],

    # Rask.ai
    ['Rask.ai','dubbing','Main','https://rask.ai'],
    ['Rask.ai','dubbing','Pricing','https://rask.ai/pricing'],
    ['Rask.ai','dubbing','Blog','https://rask.ai/blog'],
    ['Rask.ai','dubbing','Customer Stories','https://rask.ai/customer-stories'],
    ['Rask.ai','dubbing','Solution Page','https://www.rask.ai/localization-agencies'],
    ['Rask.ai','dubbing','Enterprise','https://www.rask.ai/enterprise'],
    ['Rask.ai','dubbing','Webinar Recap','https://www.rask.ai/blog/webinar-recap-key-insights-on-youtube-localization-and-monetization'],
    ['Rask.ai','dubbing','Webinar Recap','https://www.rask.ai/blog/webinar-recap-content-localization-for-business-in-2024'],
    ['Rask.ai','dubbing','Blog Post','https://rask.ai/blog/how-rask-ai-platform-assists-founders-to-grow-their-business'],
    ['Rask.ai','dubbing','Customer Story','https://rask.ai/customer-stories'],

    # Deepdub
    ['Deepdub','dubbing','Main','https://deepdub.ai'],
    ['Deepdub','dubbing','Customer Stories','https://deepdub.ai/case-studies'],
    ['Deepdub','dubbing','Solution Page','https://deepdub.ai/solution/media-entertainment'],
    ['Deepdub','dubbing','Events Hub','https://deepdub.ai/events'],
    ['Deepdub','dubbing','Press / News','https://deepdub.ai/press-release-and-news'],

    # Camb.ai
    ['Camb.ai','dubbing','Main','https://camb.ai'],
    ['Camb.ai','dubbing','Pricing','https://camb.ai/pricing'],
    ['Camb.ai','dubbing','API Docs','https://docs.camb.ai'],
    ['Camb.ai','dubbing','Blog Post','https://camb.ai/blog-post/rask-ai-alternatives'],

    # Azure Speech
    ['Azure Speech','enterprise','Main','https://azure.microsoft.com/en-us/products/ai-services/ai-speech'],
    ['Azure Speech','enterprise','Pricing','https://azure.microsoft.com/en-us/pricing/details/cognitive-services/speech-services/'],
    ['Azure Speech','enterprise','Product Page','https://azure.microsoft.com/en-us/products/cognitive-services/speech-translation'],
    ['Azure Speech','enterprise','Customer Stories','https://azure.microsoft.com/en-us/resources/customer-stories/'],
    ['Azure Speech','enterprise','API Docs','https://learn.microsoft.com/en-us/azure/ai-services/speech-service/overview'],
    ['Azure Speech','enterprise','API Docs','https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-to-text'],
    ['Azure Speech','enterprise','Blog Post','https://azure.microsoft.com/en-us/blog/improve-speechtotext-accuracy-with-azure-custom-speech/'],
    ['Azure Speech','enterprise','Blog Post','https://azure.microsoft.com/en-us/blog/from-idea-to-impact-real-world-success-stories-of-building-intelligent-apps-with-azure/'],
    ['Azure Speech','enterprise','Blog Post','https://azure.microsoft.com/en-us/blog/from-teams-to-powerpoint-10-ways-azure-ai-enhances-the-microsoft-apps-we-use-everyday/'],
]

# ── Config ─────────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent   # screenshots/ folder created next to this file
CONCURRENCY = 10                       # parallel API requests


# ── Helpers ────────────────────────────────────────────────────────────────────
def safe(s: str) -> str:
    return re.sub(r'[^\w-]', '_', s.strip()).strip('_')


def compute_paths():
    idx_map: dict[str, int] = {}
    result = []
    for co, _, typ, url in PAGES:
        idx_map.setdefault(co, 0)
        i = idx_map[co]
        idx_map[co] += 1
        rel = f"screenshots/{safe(co)}/{i:02d}_{safe(typ)}.jpg"
        result.append({'company': co, 'type': typ, 'url': url,
                        'rel': rel, 'abs': BASE_DIR / rel})
    return result


def is_cloudflare_page(html: str) -> bool:
    """Detect Cloudflare challenge or block pages."""
    markers = [
        'cf-browser-verification', 'cf_chl_opt', 'Checking your browser',
        'cf-spinner', 'Ray ID', '__cf_bm', 'cf-challenge',
        'Enable JavaScript and cookies',
    ]
    return any(m in html for m in markers)


# ── ScreenshotOne API capture ──────────────────────────────────────────────────
def capture_one(item: dict, counters: dict, failed: list) -> None:
    out: Path = item['abs']

    # Skip already-captured files (resumable)
    if out.exists() and out.stat().st_size > 5_000:
        counters['skip'] += 1
        print(f"  SKIP  {item['rel']}", flush=True)
        return

    url = item['url']
    params = urllib.parse.urlencode({
        'access_key': SCREENSHOTONE_KEY,
        'url': url,
        'full_page': 'true',
        'format': 'jpg',
        'image_quality': 82,
        'viewport_width': 1280,
        'viewport_height': 900,
        'block_ads': 'true',
        'block_cookie_banners': 'true',
        'delay': 3,
        'timeout': 40,
    })
    api_url = f'https://api.screenshotone.com/take?{params}'

    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(api_url, str(out))
        if out.exists() and out.stat().st_size > 5_000:
            counters['ok'] += 1
            print(f"  OK    {item['rel']}", flush=True)
        else:
            if out.exists():
                out.unlink()
            raise ValueError('response too small (likely API error)')
    except Exception as e:
        counters['fail'] += 1
        failed.append(item)
        print(f"  FAIL  {item['rel']}  [{e}]", flush=True)


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    if not SCREENSHOTONE_KEY:
        print('ERROR: set SCREENSHOTONE_KEY at the top of this script.', file=sys.stderr)
        sys.exit(1)

    items    = compute_paths()
    counters = {'ok': 0, 'skip': 0, 'fail': 0}
    failed: list = []

    print(f'✓ ScreenshotOne API — capturing {len(items)} pages '
          f'(concurrency={CONCURRENCY})...\n', flush=True)

    with ThreadPoolExecutor(max_workers=CONCURRENCY) as ex:
        futures = {ex.submit(capture_one, item, counters, failed): item
                   for item in items}
        for _ in as_completed(futures):
            pass  # progress printed inside capture_one

    print(f"\n{'='*60}", flush=True)
    print(f"  ✓ Captured : {counters['ok']}", flush=True)
    print(f"  → Skipped  : {counters['skip']}  (already existed)", flush=True)
    print(f"  ✗ Failed   : {counters['fail']}", flush=True)

    if failed:
        print(f"\n  Failed pages:", flush=True)
        for item in failed:
            print(f"    {item['url']}", flush=True)
        print('\n  Re-run the script — failed pages will be retried automatically.',
              flush=True)

    print(f"\nDone! Open competitive_board.html in Chrome.", flush=True)


if __name__ == '__main__':
    main()
