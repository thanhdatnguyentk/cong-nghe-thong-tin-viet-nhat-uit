import requests
import os
import sys

def test_prediction(image_path, api_url="http://127.0.0.1:8000/predict"):
    """
    Sends an image to the API and prints the result.
    
    Args:
        image_path (str): Path to the image file.
        api_url (str): URL of the predict endpoint.
    """
    if not os.path.exists(image_path):
        print(f"Error: File not found at {image_path}")
        return

    print(f"Testing with image: {image_path}")
    try:
        with open(image_path, 'rb') as f:
            files = {'file': (os.path.basename(image_path), f, 'image/jpeg')}
            response = requests.post(api_url, files=files)
        
        if response.status_code == 200:
            result = response.json()
            print("--- Success ---")
            print(f"Result: {result['result']}")
            print(f"Confidence: {result['confidence']:.4f}")
            print(f"Is Defaced: {result['is_defaced']}")
            print("Full Response:", result)
            return result
        else:
            print(f"--- FAILED (Status {response.status_code}) ---")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to server. Is it running?")
        print(f"Target URL: {api_url}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    # Example usage:
    # python test_api.py "path/to/your/image.jpg"
    
    if len(sys.argv) > 1:
        img_path = sys.argv[1]
        test_prediction(img_path)
    else:
        print("Usage: python test_api.py <path_to_image>")
        # Optional: Test with a dummy path or hardcoded one if you prefer
        # test_prediction("example.jpg")
