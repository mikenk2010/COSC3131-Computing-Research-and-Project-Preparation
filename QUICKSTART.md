# Quick Start Guide

## Setup (First Time Only)

### 1. Install Dependencies

```bash
cd LLM-Driven-Evaluative-Systems
pip install -r requirements.txt
```

### 2. Set Up HuggingFace Token

Your `.env` file is already configured with your HuggingFace token!

To verify:
```bash
cat .env
```

You should see:
```
HUGGINGFACE_TOKEN=hf_your_token_here
```

✅ **Your token is already configured!** No action needed.

## Run the Application

```bash
python app.py
```

### First Run

- Downloads **Microsoft Phi-3-mini** model (~2.4GB) - **one time only**
- Takes 2-5 minutes depending on internet speed
- Model is cached locally for future runs
- **Open-access** - no approval needed!

### Subsequent Runs

- Loads from cache (~30 seconds)
- Much faster!

## Access the Interface

Once running, open your browser to:

**http://127.0.0.1:7860**

## Using the Demo

### Tab 1: Single Perspective
- Shows the bias problem
- Select Essay B (SEA style)
- Click "Score with Western Lens Only"
- Notice the low scores!

### Tab 2: Multi-Perspective
- Shows the solution
- Select Essay B again
- Click "Score from All 3 Perspectives"
- Check BDS (should be > 0.15 = bias detected)
- See the fair MPF score

### Tab 3: Comparison Dashboard
- Click "Run Complete Analysis"
- See all 9 scores (3 essays × 3 perspectives)
- Compare before/after MPF

## Troubleshooting

### "Out of memory" error
The default Phi-3 model is already optimized for memory (~4-6GB).
If still having issues, try the even smaller model:
```python
scorer = get_scorer("TinyLlama/TinyLlama-1.1B-Chat-v1.0")  # ~1GB
```

### "Gated repo" error for LLaMA
LLaMA models require Meta approval:
1. Go to https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct
2. Click "Request Access" and accept terms
3. Wait for approval (usually instant to 24 hours)
4. Then update `app.py` to use LLaMA

### "Token not found" error
Check your `.env` file exists and has the token

### Slow performance
- Normal: 10-30 seconds per perspective
- Use Apple Silicon Mac for MPS acceleration
- Or NVIDIA GPU for CUDA

## File Structure

```
LLM-Driven-Evaluative-Systems/
├── .env                  ✅ Your HuggingFace token (gitignored)
├── .env.sample          📝 Template for others
├── app.py               🎨 Main Gradio UI
├── model.py             🤖 LLM scoring engine
├── essays.py            📄 Sample essays
├── perspectives.py      🌍 Cultural prompts
├── metrics.py           📊 BDS, JSD, MPF math
├── visualizations.py    📈 Charts
├── requirements.txt     📦 Dependencies
└── README.md            📖 Full documentation
```

## Security Note

⚠️ **Never commit `.env` to git!**

The file is already in `.gitignore` to keep your token safe.

To share with others, they should:
1. Copy `.env.sample` to `.env`
2. Add their own HuggingFace token

---

**You're all set! Run `python app.py` to start.**
