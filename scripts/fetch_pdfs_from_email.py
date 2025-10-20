import time
import requests

def save_csv(pdf_file, csv_data):
    csv_file = pdf_file.replace(".pdf", ".csv")
    with open(csv_file, "wb") as f:
        f.write(csv_data)
    print(f"Saved CSV for {pdf_file} as {csv_file}")

def convert_all_to_csv(pdf_files, api_url, max_retries=5):
    """
    Converts PDFs to CSV, handling API rate limits dynamically.
    """
    for pdf in pdf_files:
        attempt = 0
        while attempt <= max_retries:
            try:
                with open(pdf, "rb") as f:
                    response = requests.post(api_url, files={"file": f})
                
                if response.status_code == 200:
                    # Success
                    save_csv(pdf, response.content)
                    break  # move to next PDF

                elif response.status_code == 429:  # Rate limit
                    retry_after = response.headers.get("Retry-After")
                    if retry_after:
                        wait_time = int(retry_after)
                        print(f"Rate limit hit. Waiting {wait_time} seconds (Retry-After)...")
                    else:
                        # fallback exponential backoff
                        wait_time = min(2 ** attempt, 60)
                        print(f"Rate limit hit. Waiting {wait_time} seconds (exponential backoff)...")
                    time.sleep(wait_time)
                    attempt += 1

                else:
                    print(f"Error processing {pdf}: {response.status_code}")
                    break

            except requests.RequestException as e:
                wait_time = min(2 ** attempt, 60)
                print(f"Request failed ({e}). Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                attempt += 1
        else:
            print(f"Failed to process {pdf} after {max_retries} retries.")
