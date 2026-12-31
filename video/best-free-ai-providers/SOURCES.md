# Sources — 10 Best Free AI Model Providers Right Now

Every number, model name and limit in the film was checked on **29 December 2026** on the
provider's own pricing, rate-limit or docs page, except a few items marked
**(third-party reading)** because the provider does not publish the number on a public page.
That is why the title card says "prices, models & limits checked Dec 2026" and the outro says
"pricing, docs and console limits".
The film is dated December 2026; free tiers change often, so re-check before publishing or relying on it.

## Ranked picks

| # | Provider | What the film says | Where it comes from (checked 2026-12-29) |
| ---: | --- | --- | --- |
| 1 | **Google AI Studio** | Free tier for Gemini Helium, Gemini 4 Hydrogen, Gemini 3.8 Flash (also 3.6 Flash, Flash-Lite models, Gemma 4); 1M-token context on the top models; about 20 requests/day on top models; free-tier prompts are used to improve Google's products; Carbon/Neon/Pro are paid. | `aistudio.google.com/docs/pricing` and `aistudio.google.com/docs/rate-limits` (free-of-charge list, 1M context, "used to improve our products"). The ~20 requests/day (5 RPM, 250K TPM, 20 RPD for Helium, 4 Hydrogen, 3.8 Flash, 3.6 Flash, 3 Flash) is a **third-party reading** of the AI Studio console published by imisofts.com/blog/gemini-api-free-tier-limits (read 26 Dec 2026); Google's rate-limit page says text-model free limits are shown per project in AI Studio. Model status from su8.codes/blog/gemini-4-free-tier-limits (9 Dec 2026). |
| 2 | **Freebuff** | $0, no card, ads pay for it; 30 hours/day pool in the US (21 h in 16 other countries, 12 h, 5 h, 4 h on VPN); 15 h/day on DeepSeek V4.1 Flash, or 10 h on Flash Fast; unlimited messages per session; Beam 1.0, Nemotron 3.5 Lightning and Glyph Cluster do not count toward the pool; Solar Pro 4 and Solar Mini 4 are unmetered in a promotion; it is a coding agent (desktop, web, terminal), not an open API. | `freebuff.com/pricing` (checked 29 Dec 2026: Free plan, 30 hours refilled daily, DeepSeek V4.1 Flash 15hrs / Flash Fast 10hrs, unmetered list, FAQ). Regional hours from `docs.freebuff.page/free`. |
| 3 | **OpenRouter** | 30 free model variants with one key (filter `max_price=0`), including NVIDIA Nemotron 3 Ultra (550B, 1M context), GLM 5.3 (1M), Gemma 4 31B, Nemotron 3.5 Lightning; 20 requests/min; 50 requests/day with fewer than 10 credits purchased, 1,000/day after $10 in credits. | `openrouter.ai/models?max_price=0` (30 matching models, checked 29 Dec 2026) and `openrouter.ai/docs/api-reference/limits` (free usage limits table: <$10 → 20 RPM / 50 RPD; ≥$10 → 20 RPM / 1,000 RPD). |
| 4 | **Gwarden** | Limited-time promo: DeepSeek V4.1 Flash 1017 and Gemini 4 Argon at $0 per 1M tokens; 96-model OpenAI + Anthropic compatible gateway; free 7-day trial with up to $6 credit refilled every 5 hours; paid plans from $4/month; API keys are issued through a Telegram bot. | `gwarden.su` and `dev.gwarden.su` (banner "FREE DeepSeek V4.1 Flash 1017 & Gemini 4 Argon — completely free ($0 / 1M tokens), limited time", 96 models, plans), `gwarden.su/terms` (key issued via Telegram bot after subscribing to the channel). Note: Google retired Gemini 4 Argon on 15 Dec 2026 per third-party reporting; Gwarden's own site still advertises it, so the promo can change at any time. |
| 5 | **Groq** | Free plan: GPT-OSS 120B, GPT-OSS 20B, Qwen3.8 27B, Whisper large v3 / turbo; 10 requests/min, 100 requests/day, 8K tokens/min, 200K tokens/day per model. | `console.groq.com/docs/rate-limits` (checked 29 Dec 2026). Groq calls the table a high-level summary of base limits and says exact organisation limits are on the console Limits page. |
| 6 | **Qwen Chat** | Free chat with Qwen3.7-Plus, Qwen3.8-Max and Qwen4-Max; 1M-token context; guest mode; 40 video credits/day for signed-in users; daily limits not published. | `chat.qwen.ai` (checked 29 Dec 2026: Qwen3.7-Plus default, guest chat, Log in / Sign up) and `qwen.ai` ("free to use, open to all"). **Third-party reading:** the Qwen3.8-Max / Qwen4-Max list, the 1M context on those models and the 40 daily video credits come from published checks on 23–24 Dec 2026 (blog.paulbreit.com/how-to-use-qwen, solamobile.com/en/qwen/free, hokai.io/hub/tools/qwen). |
| 7 | **DeepSeek** | Web chat and app are free on DeepSeek V4.1 Flash, updated to V4.1-Flash-1214 on 14 Dec 2026; 1M-token context; DeepThink + Search; the API is paid from $0.15 per 1M input tokens and $0.60 per 1M output tokens off-peak (peak is double). Catch card: "No free API. The API is paid per token." | `deepseek.com/en/` (V4.1-Flash-1214 banner, DeepThink, Search, "Chat with DeepSeek", checked 29 Dec 2026); `api-docs.deepseek.com/quick_start/pricing` (deepseek-flash = V4.1-Flash-1214, 1M context, off-peak $0.15 / $0.60, peak $0.30 / $1.20 per 1M). Third-party usage notes (toolcolumn.com/tools/deepseek, 25 Dec 2026) report no published message cap for the free apps; the film does not claim a cap. |
| 8 | **Cloudflare Workers AI** | 10,000 Neurons per day free on the Workers Free plan ($0.011 per 1,000 Neurons after); free-eligible models include GPT-OSS 120B and 20B, Llama 4 Scout, Gemma 4 26B, Llama 3.1 8B, Mistral 7B; frontier models (DeepSeek V4.1 Flash, GLM 5.3, Kimi K2.6/K2.7, etc.) need a paid billing method. | `developers.cloudflare.com/workers-ai/platform/pricing/` (checked 29 Dec 2026: 10,000 Neurons/day free allowance, per-model neuron prices, list of models that require a paid billing method). |
| 9 | **Mistral** | Free Vibe plan: latest models, 100+ connectors, 2 project folders, up to 5 scheduled tasks; limited messages, web searches and coding sessions; no free API (API keys fail until prepaid credits or a paid plan). | `mistral.ai/pricing` (checked 29 Dec 2026). **Third-party reading:** no free API usage per `docs.mistral.ai/admin/billing-usage/usage-limits`, quoted by gravity.fast/data/free-llm-api-tiers and freeaiindex.cn (checked 9–25 Dec 2026). |
| 10 | **Kaggle** | Free NVIDIA Tesla P100 GPU, 30 hours per week (sometimes higher), resets weekly; notebooks, datasets and 56K+ models; not a chat app; 60-minute idle timeout for interactive sessions. | `kaggle.com/docs/efficient-gpu-usage` (checked 29 Dec 2026: free P100, weekly quota "30 hours or sometimes higher", 60 minute idle timeout); `kaggle.com` (56K+ models, 824K datasets). |

## Candidates checked and left out (honest exclusions)

| Candidate | Why it is not in the ten |
| --- | --- |
| GitHub Models | Fully retired on 30 July 2026: playground, catalog and inference API are gone (`docs.github.com/en/github-models/use-github-models/prototyping-with-ai-models`). |
| Cerebras | No permanent free tier. New accounts get $5 in trial credits for 30 days after adding a verified payment method (`inference-docs.cerebras.ai/support/rate-limits`, FAQ, checked 29 Dec 2026). |
| Hugging Face Inference Providers | Free accounts get no monthly inference credits any more; PRO ($ paid) gets $2.00/month (`huggingface.co/docs/inference-providers/pricing`). |
| Together AI | No free allowance; first credit purchase must be at least $15 (docs.together.ai, via gravity.fast/free-llm-api-tiers). Its pricing page lists one free model (Ternary Bonsai 27B), not a free tier. |

## Scores and ranking

The **Free Value Score** on screen is our own editorial rating out of 10 (model strength, how much you get for $0, and how easy it is to start). The provider facts beside it are not editorial.

## Screenshots

All ten screenshots in `screenshots/` are real captures of the provider sites, taken on 29 December 2026 in a desktop browser:

| File | URL captured |
| --- | --- |
| `01-google-ai-studio.png` | `aistudio.google.com` (redirects to `/welcome`) |
| `02-freebuff.png` | `freebuff.com/pricing` (redirects to `/plans`), scrolled to the Free plan card |
| `03-openrouter.png` | `openrouter.ai/models?max_price=0`, scrolled to the model table |
| `04-gwarden.png` | `gwarden.su` |
| `05-groq.png` | `groq.com` |
| `06-qwen-chat.png` | `chat.qwen.ai` |
| `07-deepseek.png` | `deepseek.com/en/` |
| `08-cloudflare.png` | `developers.cloudflare.com/workers-ai/platform/pricing/` |
| `09-mistral.png` | `mistral.ai/pricing` (cookie dialog dismissed) |
| `10-kaggle.png` | `kaggle.com` (cookie notice dismissed) |

## Images, motion and finish (31 December 2026)

- Every provider visual in the film is one of the ten real screenshots listed above. The title mosaic is built from the same ten captures.
- `images/hook-code.jpg` is an AI-generated, illustrative opening photo (made with Freebuff image generation on 29 December 2026). It does not show a real person, product or event. It is the only generated still used in the film, and it appears only in the first two seconds; from "Free." on, the hook is live city-night B-roll.
- All other moving backgrounds are real Pexels b-roll clips (see README).
- The 31 December master adds a photographic finish in `scripts/render.py`: soft bloom on the highlights, animated film grain and a gentle lens vignette, plus slightly brighter B-roll under the ranked cards. The title mosaic is animated so each real screenshot tile drifts on its own phase.
- The 31 December master keeps the 29 December audio mix. Freebuff sound tools returned "This sound cannot be made right now" on 31 December 2026 for a voiceover test, a music test and a sound-effect test, so the Edge TTS voice, the CC BY 4.0 music bed and the CC0 SFX were kept. The image tool was busy on 31 December 2026, so no further generated stills were added.
- The facts were not re-checked on 31 December; the on-screen check date is 29 December 2026 and this is dated in the script.

## Not used: YouTube upload

Nothing was uploaded to YouTube. The film is ready for Cameron to review and upload.
