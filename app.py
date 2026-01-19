from flask import Flask, render_template_string, request
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import os

app = Flask(__name__)

# ======================
# 1️⃣ Load CSV & Train Model
# ======================
try:
    df = pd.read_csv("test.csv", encoding='latin1')
except UnicodeDecodeError:
    df = pd.read_csv("test.csv", encoding='ISO-8859-1')

df = df[['text', 'sentiment']].dropna()

X = df['text']
y = df['sentiment']

# Split & vectorize
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
X_train_tfidf = vectorizer.fit_transform(X_train)

# Train model
model = MultinomialNB()
model.fit(X_train_tfidf, y_train)

# ======================
# 2️⃣ Tailwind-Powered Frontend
# ======================
html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Smart Sentiment Analyzer</title>

<!-- Tailwind CDN -->
<script src="https://cdn.tailwindcss.com"></script>
<script>
  tailwind.config = {
    theme: {
      extend: {
        colors: {
          brand: { 50: '#f5fbff', 500: '#0ea5a3', 700: '#057a7a' }
        }
      }
    }
  }
</script>

<style>
  textarea:focus { outline: none; box-shadow: 0 0 0 4px rgba(14,165,163,0.1); }
  .glass { backdrop-filter: blur(8px); background: rgba(255,255,255,0.7); }
</style>
</head>
<body class="min-h-screen bg-gradient-to-b from-sky-50 to-white flex items-center justify-center p-6">

<main class="w-full max-w-3xl">
  <div class="rounded-2xl shadow-lg overflow-hidden glass border border-slate-200">
    <div class="flex items-center justify-between px-6 py-4 bg-white/70">
      <div class="flex items-center gap-4">
        <div class="w-12 h-12 rounded-lg bg-gradient-to-br from-emerald-400 to-teal-600 flex items-center justify-center text-white text-xl font-semibold">S</div>
        <div>
          <h1 class="text-2xl font-semibold text-slate-800">Smart Sentiment Analyzer</h1>
          <p class="text-sm text-slate-500">Fast, simple sentiment analysis with confidence level</p>
        </div>
      </div>
    </div>

    <div class="p-6 bg-gradient-to-b from-white/70 to-white/40">
      <form method="post" class="space-y-4">
        <label class="block text-sm font-medium text-slate-700">Enter text</label>
        <textarea name="text" rows="5"
          class="w-full rounded-xl border border-slate-200 p-4 text-slate-700 text-lg resize-y focus:ring-0"
          placeholder="Type your message, tweet or review here...">{{ user_text }}</textarea>

        <div class="flex items-center gap-3">
          <button type="submit"
            class="inline-flex items-center gap-2 bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white font-medium px-4 py-2 rounded-lg shadow">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
            Predict Sentiment
          </button>

          <button type="button" onclick="fillExamples()"
            class="px-3 py-2 rounded-lg border border-slate-200 text-sm bg-white hover:bg-slate-50">
            Try examples
          </button>

          <div class="ml-auto text-sm text-slate-500"><span class="font-medium">Confidence shown</span></div>
        </div>
      </form>

      {% if prediction_text %}
      <div class="mt-6 rounded-xl p-4 border border-slate-100 shadow-sm bg-white">
        <div class="flex items-center justify-between gap-4">
          <div class="flex items-center gap-4">
            <div id="sentiment-pill" class="px-3 py-1 rounded-full text-sm font-semibold" style="color: {{ prediction_color }}">
              {{ prediction_text }}
            </div>
            <div class="text-sm text-slate-600">Confidence: <span class="font-semibold">{{ confidence }}%</span></div>
          </div>

          <div class="w-48">
            <div class="w-full h-3 bg-slate-100 rounded-full overflow-hidden">
              <div style="width: {{ confidence }}%;" class="h-3 rounded-full"></div>
            </div>
          </div>
        </div>

        <p class="mt-3 text-sm text-slate-600">
          Tip: use short and clear sentences for best prediction accuracy.
        </p>
      </div>
      {% endif %}

      <div class="mt-6 text-xs text-slate-500 text-center">
        Built for free • Tailwind UI • Flask Backend untouched
      </div>
    </div>
  </div>
</main>

<script>
function fillExamples(){
  const samples = [
    "I absolutely love this! Best product ever.",
    "This is terrible. I'm disappointed.",
    "It's okay, not too bad but not great either."
  ];
  const textarea = document.querySelector('textarea[name="text"]');
  const current = textarea.value || "";
  let next = samples[0];
  if (current === samples[0]) next = samples[1];
  else if (current === samples[1]) next = samples[2];
  textarea.value = next;
  textarea.focus();
}

document.addEventListener('DOMContentLoaded', function(){
  const confidenceText = "{{ confidence if confidence is not none else '' }}";
  const predictionColor = "{{ prediction_color if prediction_color else 'black' }}";
  const bar = document.querySelector('.w-48 .h-3.rounded-full');
  if (bar && confidenceText !== ''){
    const val = parseFloat(confidenceText);
    bar.style.width = (Math.min(Math.max(val, 0), 100)) + '%';
    if (predictionColor.toLowerCase() === 'green') bar.style.background = '#10b981';
    else if (predictionColor.toLowerCase() === 'red') bar.style.background = '#ef4444';
    else bar.style.background = '#f97316';
  }
});
</script>

</body>
</html>
"""

# ======================
# 3️⃣ Flask Routes
# ======================
@app.route("/", methods=["GET", "POST"])
def home():
    prediction_text = None
    prediction_color = "black"
    confidence = None
    user_text = ""
    
    if request.method == "POST":
        user_text = request.form.get("text", "")
        if user_text.strip() != "":
            features = vectorizer.transform([user_text])
            prediction = model.predict(features)[0]
            probs = model.predict_proba(features)[0]
            max_prob = max(probs)
            confidence = round(max_prob * 100, 2)
            
            prediction_text = f"Predicted Sentiment: {prediction}"
            
            if prediction.lower() == "positive":
                prediction_color = "green"
            elif prediction.lower() == "negative":
                prediction_color = "red"
            else:
                prediction_color = "orange"
    
    return render_template_string(html_template,
                                  prediction_text=prediction_text,
                                  prediction_color=prediction_color,
                                  confidence=confidence,
                                  user_text=user_text)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))  # Render sets PORT automatically
    app.run(host="0.0.0.0", port=port, debug=True)