import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr
from verify import verify_report
from security.guardian import guard_input

CITIES = [
    "Accra", "Nairobi", "Lagos", "Abuja", "Kampala",
    "Dar es Salaam", "Johannesburg", "Cairo", "Casablanca",
    "Kano", "Ibadan", "Kumasi", "Addis Ababa", "Dakar",
    "London", "Delhi", "Mumbai", "Beijing", "New York",
    "Los Angeles", "Paris", "Berlin", "Sydney", "São Paulo",
    "Tokyo", "Jakarta", "Dhaka", "Karachi", "Istanbul"
]

def run_verification(citizen_report, city):
    if not citizen_report.strip():
        return "⚠️ Please enter a report.", "", "", ""

    # Guardian security check
    guard_result = guard_input(citizen_report)
    if not guard_result["safe"]:
        return (
            "🚨 BLOCKED — Prompt Injection Detected",
            "Your input was flagged as a potential prompt injection attack.",
            guard_result["reason"][:150],
            "N/A"
        )

    # Run verification
    result = verify_report(citizen_report, city)
    return (
        result["verdict"],
        result["reason"],
        result["citation"],
        result["confidence"]
    )

with gr.Blocks(title="CitizenGuard", theme=gr.themes.Soft()) as demo:
    gr.Markdown("""
    # 🌍 CitizenGuard
    ### AI-Verified Citizen Environmental Reports
    Submit an environmental observation. CitizenGuard verifies it against
    real sensor data and flags any manipulation attempts.
    ---
    """)

    with gr.Row():
        with gr.Column(scale=2):
            report_input = gr.Textbox(
                label="Your Environmental Report",
                placeholder="Describe what you observed — air quality, pollution, unusual smells, smoke, etc.",
                lines=5
            )
            city_input = gr.Dropdown(
                label="Select City",
                choices=CITIES,
                value="Accra"
            )
            submit_btn = gr.Button("🔍 Verify Report", variant="primary", size="lg")

        with gr.Column(scale=2):
            verdict_output = gr.Textbox(
                label="✅ Verdict",
                interactive=False
            )
            reason_output = gr.Textbox(
                label="📋 Reason",
                interactive=False,
                lines=3
            )
            citation_output = gr.Textbox(
                label="📊 Data Citation",
                interactive=False,
                lines=2
            )
            confidence_output = gr.Textbox(
                label="🎯 Confidence",
                interactive=False
            )

    gr.Markdown("""
    ---
    **Data Source:** [OpenAQ](https://openaq.org) — Real-time public air quality sensors worldwide.
    **Security:** All inputs are screened by the Guardian layer against prompt injection attacks.
    **Built by:** Daniel Ossai — AISec Plus Bootcamp Portfolio Project
    """)

    submit_btn.click(
        fn=run_verification,
        inputs=[report_input, city_input],
        outputs=[verdict_output, reason_output, citation_output, confidence_output]
    )

if __name__ == "__main__":
    demo.launch()