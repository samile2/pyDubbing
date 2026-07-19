from io import BytesIO
from pathlib import Path

import pysrt
from pydub import AudioSegment
import boto3

Path("tmp").mkdir(exist_ok=True)

# Configuration
aws_credential = {
    "aws_access_key_id": "XXXXXXXXXXXXXXXX",
    "aws_secret_access_key": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "region_name": "us-west-2",
}
english_srt = "Fables_EN.srt"
speaker_voices = {
    "SPEAKER_00": "Gabrielle",  # Narratrice - voix féminine
    "SPEAKER_01": "Remi",       # Renard - voix masculine
    "SPEAKER_02": "Liam",       # Corbeau - voix masculine
}
output_mp3 = "Fables.mp3"


boto3_session = boto3.Session(**aws_credential)

polly_client = boto3_session.client('polly')

translate = boto3_session.client(service_name='translate', use_ssl=True)


response = polly_client.describe_voices(
    Engine='neural',
    LanguageCode='fr-CA',
    IncludeAdditionalLanguageCodes=False
)
print(response)

subs = pysrt.open(english_srt, encoding='utf8')

time_ms=0
previous_duration=0
previous_duration_deficite=0
audio=AudioSegment.empty()

for i,sub in enumerate(subs):
    start=sub.start
    new_time_ms=((start.hours * 60 + start.minutes) * 60 + start.seconds) * 1000 + start.milliseconds

    if new_time_ms-time_ms-previous_duration-previous_duration_deficite>=0:
        audio+=AudioSegment.silent(duration=new_time_ms-time_ms-previous_duration-previous_duration_deficite)
        previous_duration_deficite=0
    else :
        previous_duration_deficite=(new_time_ms-time_ms-previous_duration-previous_duration_deficite)*-1


    who,text=sub.text.split("]: ",1)
    who=who[1:]


    result = translate.translate_text(Text=text, 
                                    SourceLanguageCode="en", TargetLanguageCode="fr")
                                    
    text_fr=result.get('TranslatedText')


    if who not in speaker_voices:
        raise ValueError(
            f"Aucune voix AWS Polly configurée pour {who}. "
            "Ajoutez cet intervenant dans speaker_voices."
        )
    who = speaker_voices[who]
    

    response = polly_client.synthesize_speech(VoiceId=who,
                OutputFormat='mp3', 
                Text = text_fr,
                Engine = 'neural')

    print(who+":"+text+"="+text_fr)

    file_name="tmp/tmp_"+str(i)+".mp3"
    
    file = open(file_name, 'wb')
    file.write(response['AudioStream'].read())
    file.close()


    audio_seg=AudioSegment.from_file(file_name)
    previous_duration=len(audio_seg)
    audio+=audio_seg
    time_ms=new_time_ms

    print(str(i+1)+"/"+str(len(subs)))
audio.export(output_mp3, format="mp3")

