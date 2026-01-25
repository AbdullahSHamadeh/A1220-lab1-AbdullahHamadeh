"""OpenAI client utilities for extracting receipt information using an LLM."""

# gpt.py
import json
from openai import OpenAI


def sanitize_amount(amount):
    """Normalize the extracted amount value.

    Removes a leading '$' symbol if present and converts the value to float.

    Args:
        amount: The amount value returned by the language model. Usually a string.

    Returns:
        A float if conversion succeeds, otherwise None.
    """
    if amount is None:
        return None

    # Convert non-strings (e.g., numbers) to string safely
    s = str(amount).strip()

    # Remove a dollar sign if present anywhere
    s = s.replace("$", "").strip()

    try:
        return float(s)
    except ValueError:
        return None


client = OpenAI()

CATEGORIES = ["Meals", "Transport", "Lodging", "Office Supplies", 
"Entertainment", "Other"]

def extract_receipt_info(image_b64):
    """Extract structured receipt information from a base64-encoded image.

    The function sends the receipt image to a large language model and
    extracts the date, total amount, vendor name, and category.

    Args:
        image_b64: Base64-encoded receipt image.

    Returns:
        A dictionary containing extracted receipt fields:
        date, amount, vendor, and category.
    """
    prompt = f"""
You are an information extraction system.
Extract ONLY the following fields from the receipt image:

date: the receipt date as a string
amount: the total amount paid as it appears on the receipt
vendor: the merchant or vendor name
category: one of [{", ".join(CATEGORIES)}]

Return EXACTLY one JSON object with these four keys and NOTHING ELSE.
Do not include explanations, comments, or formatting.
Do not wrap the JSON in markdown.
If a field cannot be determined, use null.

The output must be valid JSON.
"""
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        seed=43,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_b64}"
                        }
                    }
                ]
            }
        ]
    )
    data = json.loads(response.choices[0].message.content)
    data["amount"] = sanitize_amount(data.get("amount"))
    return data


