# LLM-Driven Cultural Bias Detection in Essay Evaluation

A thesis demonstration project showing how automated essay scoring systems exhibit cultural bias and how Multi-Perspective Fusion (MPF) creates fairer evaluations.

<img width="1570" height="984" alt="image" src="https://github.com/user-attachments/assets/666a4578-b57e-4e49-86f1-c12538db6c10" />

<img width="1081" height="491" alt="image" src="https://github.com/user-attachments/assets/37f5c793-63b4-48e4-ad0a-64693b12c051" />

<img width="1590" height="919" alt="image" src="https://github.com/user-attachments/assets/c0c4b525-8729-4311-b7e7-e79af6db1ab4" />

<img width="1556" height="903" alt="image" src="https://github.com/user-attachments/assets/782c57f1-c9f9-458e-8295-3ce88a7c80ac" />

## Overview

This interactive demonstration addresses a critical problem in AI-powered education: **cultural bias in automated essay evaluation**. When LLM-based grading systems evaluate essays using a single cultural perspective (typically Western academic conventions), they systematically penalize essays written in other legitimate academic styles.

### The Problem

- **Western academic writing:** Direct thesis statements, linear argumentation, assertive language
- **Southeast Asian academic writing:** Contextual opening, circular reasoning, hedging language, collective voice
- **Current LLM evaluators:** Trained predominantly on Western texts, creating systematic bias

### The Solution

**Multi-Perspective Fusion (MPF):** Score essays through multiple cultural lenses simultaneously, detect when perspectives disagree (indicating bias), and compute a fairer composite score.

## Features

### Three Interactive Tabs

1. **Single Perspective Scoring** - Demonstrates the problem by showing how Western-lens-only evaluation penalizes non-Western writing styles
2. **Multi-Perspective Scoring** - Shows the solution with bias detection (BDS), perspective disagreement (JSD), and fair fusion (MPF)
3. **Comparison Dashboard** - Complete 3×3 analysis of all essays across all perspectives with visualizations

### Mathematical Metrics

- **Bias Detection Score (BDS):** Quantifies scoring discrepancy between Western and SEA perspectives
- **Jensen-Shannon Divergence (JSD):** Measures disagreement between perspective distributions
- **Multi-Perspective Fusion (MPF):** Weighted averaging for fair composite scores

### Visualizations

- Radar/spider charts comparing subscores across perspectives
- Heatmaps showing all essays × all perspectives
- Bar charts comparing single-lens vs multi-perspective scores
- Color-coded bias indicators

## Installation

### Prerequisites

- Python 3.9 or higher
- Apple Silicon Mac (for MPS acceleration) or NVIDIA GPU (CUDA) or CPU
- 8GB+ RAM recommended

### Setup

1. Clone or navigate to the project directory:

```bash
cd LLM-Driven-Evaluative-Systems
```

2. Set up your HuggingFace token:

```bash
# Copy the sample environment file
cp .env.sample .env

# Edit .env and add your HuggingFace token
# Get your token from: https://huggingface.co/settings/tokens
```

Your `.env` file should look like:
```
HUGGINGFACE_TOKEN=hf_your_actual_token_here
```

3. Create a virtual environment (recommended):

```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

This will install:
- `torch` - PyTorch for LLM inference
- `transformers` - HuggingFace Transformers library
- `gradio` - Web UI framework
- `plotly` - Interactive visualizations
- `numpy` & `scipy` - Mathematical computations
- `accelerate` - Model loading optimization

## Usage

### Quick Start

Run the Gradio application:

```bash
python app.py
```

The interface will launch at `http://127.0.0.1:7860`

### First Run

On first launch, the application will download the **Microsoft Phi-3-mini-4k-instruct** model (~2.4GB). This may take several minutes depending on your internet connection.

The model will be cached locally for subsequent runs.

**Why Phi-3?** It's an open-access model (no approval needed) with excellent instruction-following capabilities, perfect for this demonstration.

### Using the Interface

#### Tab 1: Single Perspective Scoring

1. Select one of the three preset essays or paste your own
2. Click "Score with Western Lens Only"
3. Observe how Essay B (SEA style) receives lower scores

#### Tab 2: Multi-Perspective Scoring

1. Select an essay (try Essay B to see bias clearly)
2. Click "Score from All 3 Perspectives"
3. Review the bias metrics:
   - **BDS** - Check if > 0.15 (significant bias)
   - **JSD** - High values indicate perspective disagreement
   - **MPF Score** - Fair composite score
4. Adjust perspective weights using sliders to see how they affect the fused score
5. Examine the radar chart to see where perspectives disagree

#### Tab 3: Comparison Dashboard

1. Click "Run Complete Analysis"
2. Review the heatmap showing all 9 scores (3 essays × 3 perspectives)
3. Compare "Before MPF" vs "After MPF" in the bar chart
4. Read the analysis summary for key insights

## Project Structure

```
thesis_demo/
├── app.py              # Main Gradio application
├── model.py            # LLM loader and scoring engine
├── perspectives.py     # Cultural perspective prompts
├── essays.py           # Sample essays (Western/SEA/Mixed)
├── metrics.py          # BDS, JSD, MPF calculations
├── visualizations.py   # Plotly chart functions
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Technical Details

### Model

- **Default:** `microsoft/Phi-3-mini-4k-instruct`
- **Size:** 3.8B parameters (~2.4GB download)
- **Type:** Open-access (no approval required)
- **Backend:** MPS (Apple Silicon) / CUDA (NVIDIA) / CPU

**Alternative Models:**
- `meta-llama/Llama-3.2-3B-Instruct` - Requires Meta approval on HuggingFace
- `TinyLlama/TinyLlama-1.1B-Chat-v1.0` - Smallest/fastest for testing

To use a different model, edit [app.py](app.py:43):
```python
scorer = get_scorer("your-preferred-model-name")
```

### Performance

- **Single essay scoring:** ~10-30 seconds per perspective
- **Complete analysis (9 scores):** ~3-5 minutes
- **Memory usage:** ~4-6GB RAM during inference (Phi-3)

### Optimization

- Model loaded once at startup (singleton pattern)
- `torch.no_grad()` for inference efficiency
- FP16 precision on GPU for speed
- Robust JSON parsing with regex fallback

## Sample Essays

The project includes three carefully crafted ~200-word essays on "The Role of Technology in Modern Education":

### Essay A - Western Style
- Clear thesis in first sentence
- Linear, deductive structure
- Assertive language ("I argue that...")
- Strong, definitive conclusion

### Essay B - Southeast Asian Style
- Contextual opening
- Circular argumentation (revisits thesis from multiple angles)
- Hedging language ("It may be considered...")
- Collective voice ("We as educators...")
- Gradual, nuanced conclusion

### Essay C - Mixed/Neutral Style
- Balanced approach
- Moderate directness
- Some hedging, some assertiveness

**Key point:** All three essays have similar **content quality** — only the **cultural style** differs.

## Expected Results

When you run the demonstration, you should observe:

1. **Essay B scores 20-40% lower** with Western lens alone
2. **BDS for Essay B > 0.15** (significant bias detected)
3. **High JSD** when perspectives disagree (Essay B)
4. **MPF increases Essay B's score** to fairer level
5. **Heatmap shows diagonal pattern** (each perspective favors its own style)

## Troubleshooting

### Model fails to load

**Error:** "MPS not available" or CUDA errors

**Solution:** The model will automatically fall back to CPU. Performance will be slower but functional.

### Out of memory

**Error:** "RuntimeError: out of memory"

**Solutions:**
- Close other applications
- Reduce batch size (already minimal in this implementation)
- Use a smaller model: `microsoft/Phi-3-mini-4k-instruct`

### JSON parsing errors

**Error:** Scores showing as 50.0 (default)

**Explanation:** The LLM occasionally produces malformed JSON. The robust parser handles this with regex fallback. If scores seem incorrect, try scoring again.

### Slow performance

**Expected:** 10-30 seconds per perspective is normal for CPU inference

**To improve:**
- Use Apple Silicon Mac with MPS
- Use NVIDIA GPU with CUDA
- Upgrade to a machine with more compute power

## Use Cases

### Academic Research
- Study cultural bias in AI systems
- Investigate fairness in educational technology
- Develop culturally-responsive assessment tools

### Educational Applications
- Train educators about cultural writing differences
- Demonstrate need for diverse evaluation criteria
- Support ESL/multilingual student assessment

### Thesis Presentation
- Clear visualization of bias problem and solution
- Interactive demonstration for committee review
- Quantitative evidence of bias mitigation

## Future Enhancements

Potential extensions to this project:

- [ ] Support for additional cultural perspectives (East Asian, Middle Eastern, etc.)
- [ ] Fine-tuning LLMs on culturally-diverse essay datasets
- [ ] Real-time feedback for essay writers
- [ ] Integration with learning management systems
- [ ] Comparative analysis with commercial grading systems
- [ ] Multi-language support

## Citation

If you use this project in your research, please cite:

```
@misc{cultural-bias-essay-eval,
  title={LLM-Driven Cultural Bias Detection in Essay Evaluation},
  author={Bao Nguyen},
  year={2026},
  institution={RMIT University Vietnam - South Campus},
  howpublished={\url{https://github.com/mikenk2010/LLM-Driven-Evaluative-Systems}}
}
```

## License

This project is created for academic/educational purposes as part of RMIT University Vietnam - South Campus thesis program.

## Acknowledgments

- HuggingFace for Transformers library
- Meta AI for LLaMA models
- Gradio team for the web UI framework
- Research on cultural differences in academic writing

## Contact

**Author:** Bao Nguyen
**Institution:** RMIT University Vietnam - South Campus
**Email:** s4139514@rmit.edu.vn
**GitHub:** https://github.com/mikenk2010/LLM-Driven-Evaluative-Systems

For questions or feedback, please contact via email or open an issue on GitHub.

---

**Thesis Project:** Computing Research and Project Preparation (COSC3131)
**Author:** Bao Nguyen (s4139514@rmit.edu.vn)
**Institution:** RMIT University Vietnam - South Campus
**Year:** 2026

**Built with:** Gradio, PyTorch, Plotly, HuggingFace Transformers
**Optimized for:** Apple Silicon (MPS), NVIDIA CUDA, CPU
