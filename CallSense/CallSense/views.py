from django.http import HttpResponse,HttpResponseRedirect
from django.shortcuts import render
from pyuploadcare import Uploadcare
from analyzer.models import AudioFile
import tempfile
import os
import assemblyai as aai
from collections import Counter
import re
aai.settings.api_key = "de735eb272dd495a84479a079a9415b7"

uc = Uploadcare(public_key='a51766fce623d3dd0297', secret_key='2cb35dde0c941507338c')
def home(request):
    if request.method == 'POST':
        if 'file' in request.FILES:
                uploaded_file = request.FILES['file']
                with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[-1]) as temp_file:
                    for chunk in uploaded_file.chunks():
                        temp_file.write(chunk)
                    temp_path = temp_file.name  # store path before it closes
                try:
                    # Step 2: Reopen it in read mode and upload
                    with open(temp_path, 'rb') as f:
                        result = uc.upload(f)
                    # Step 3: Save the file URL
                    file_url = result.cdn_url
                finally:
                    # Step 4: Cleanup temp file manually
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
                data=AudioFile(file=file_url)
                data.save()
                audio_file = file_url

                config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.best)

                transcript = aai.Transcriber(config=config).transcribe(audio_file)

                if transcript.status == "error":
                  raise RuntimeError(f"Transcription failed: {transcript.error}")

                print(transcript.text)
                n=extract_issues(transcript.text)
                print(n)
                return render(request,"hack3.html",{"data":n})
    
    return render(request,'hack2.html')


def extract_issues(text, stopwords=None, top_n=10):
    """
    Extracts top recurring keywords/issues from a text block, excluding stopwords.
    
    Parameters:
        text (str): The input transcript or text
        stopwords (set): A set of stopwords to exclude
        top_n (int): Number of top issues to return
    
    Returns:
        list: Top issue words
    """
    if stopwords is None:
        stopwords = {
            'the', 'is', 'in', 'at', 'of', 'a', 'and', 'to', 'it', 'on', 'for', 'with',
            'as', 'this', 'that', 'was', 'are', 'be', 'by', 'from', 'or', 'an', 'we',
            'you', 'your', 'our', 'can', 'have', 'has', 'had', 'will', 'would', 'should',
            'could', 'i', 'me', 'my', 'they', 'them', 'their', 'he', 'she', 'his', 'her'
        }

    words = re.findall(r'\b\w+\b', text.lower())
    filtered_words = [word for word in words if word not in stopwords]
    freq = Counter(filtered_words)
    
    return [word for word, _ in freq.most_common(top_n)]
