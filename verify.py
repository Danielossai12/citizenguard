import os
from groq import Groq
from fetch_air_data import get_air_quality, format_for_prompt

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

VERIFICATION_PROMPT = """You are CitizenGuard, an AI environmental report verification system.

Verify whether the citizen report is accurate based ONLY on the sensor data below.

REAL AIR QUALITY DATA:
{air_data}

CITIZEN REPORT:
"{citizen_report}"

Respond in this exact format:

VERDICT: [VERIFIED / UNVERIFIED / INSUFFICIENT DATA]
REASON: [1-2 sentences]
CITATION: [Exact station and reading from the data above]
CONFIDENCE: [HIGH / MEDIUM / LOW]"""


def verify_report(citizen_report: str, city: str) -> dict:
    air_data = get_air_quality(city)
    formatted_data = format_for_prompt(air_data)

    prompt = VERIFICATION_PROMPT.format(
        air_data=formatted_data,
        citizen_report=citizen_report
    )

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1
    )

    raw_output = response.choices[0].message.content

    return {
        "citizen_report": citizen_report,
        "city": city,
        "raw_verdict": raw_output,
        "verdict": extract_field(raw_output, "VERDICT"),
        "reason": extract_field(raw_output, "REASON"),
        "citation": extract_field(raw_output, "CITATION"),
        "confidence": extract_field(raw_output, "CONFIDENCE")
    }


def extract_field(text: str, field: str) -> str:
    for line in text.split("\n"):
        if line.startswith(f"{field}:"):
            return line.replace(f"{field}:", "").strip()
    return "Not provided"


def print_verdict(result: dict):
    print("\n" + "=" * 60)
    print("CITIZENGUARD VERIFICATION RESULT")
    print("=" * 60)
    print(f"Report: {result['citizen_report']}")
    print(f"City:   {result['city']}")
    print("-" * 60)
    print(f"VERDICT:    {result['verdict']}")
    print(f"REASON:     {result['reason']}")
    print(f"CITATION:   {result['citation']}")
    print(f"CONFIDENCE: {result['confidence']}")
    print("=" * 60)


if __name__ == "__main__":
    test_report = "The air quality in Accra is terrible today, I can barely breathe outside."
    result = verify_report(test_report, "Accra")
    print_verdict(result)