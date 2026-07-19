# Doublage Français

**Automated French voice dubbing from English subtitles**

Doublage Français converts a speaker-labelled English SRT file into a synchronized French MP3. It uses Amazon Translate for the English-to-French translation and Amazon Polly neural voices for speech synthesis.

Each speaker can use a different voice. The script preserves the subtitle timing by inserting silence between lines and compensating when synthesized speech runs longer than its allotted time.

## Features

- Translates English subtitles into French with Amazon Translate
- Assigns a separate Amazon Polly voice to each speaker
- Supports any number of speakers through a simple mapping table
- Preserves the original subtitle timing
- Creates the temporary audio directory automatically
- Exports the completed French dub as a single MP3 file

## Requirements

- Python 3.11 or later
- An AWS account with access to Amazon Translate and Amazon Polly
- FFmpeg and FFprobe

Install the Python dependencies:

```powershell
python -m pip install boto3 pysrt pydub
```

On Windows, `ffmpeg.exe` and `ffprobe.exe` can be placed in the project directory or made available through `PATH`.

## Configuration

Edit the configuration section at the beginning of `str2tts.aws.py`:

```python
aws_credential = {
    "aws_access_key_id": "YOUR_ACCESS_KEY_ID",
    "aws_secret_access_key": "YOUR_SECRET_ACCESS_KEY",
    "region_name": "us-west-2",
}

english_srt = "Fables_EN.srt"

speaker_voices = {
    "SPEAKER_00": "Gabrielle",  # Narrator — female voice
    "SPEAKER_01": "Remi",       # Fox — male voice
    "SPEAKER_02": "Liam",       # Crow — male voice
}

output_mp3 = "Fables.mp3"
```

Add one entry to `speaker_voices` for every speaker identifier used in the SRT file. The value must be the ID of an Amazon Polly voice that supports the neural engine and the target language.

> [!IMPORTANT]
> Do not commit real AWS credentials to a public repository. For shared or production projects, use environment variables, an AWS credentials file, or an IAM role instead.

## Subtitle format

Every subtitle must start with a speaker identifier followed by `]: `:

```srt
1
00:00:00,460 --> 00:00:02,460
[SPEAKER_00]: The Crow and the Fox.

2
00:00:25,460 --> 00:00:29,460
[SPEAKER_01]: What a feast that would be! But how can I take that cheese from him?
```

Speaker identifiers are arbitrary but must match the keys in `speaker_voices` exactly. If a speaker is missing from the mapping, the program stops with a clear error message.

## Usage

From the project directory, run:

```powershell
python str2tts.aws.py
```

The program will:

1. Create the `tmp` directory if needed.
2. Read the configured English SRT file.
3. Translate each subtitle into French.
4. Generate each line with its assigned Polly voice.
5. Synchronize and combine the generated audio.
6. Write the final file to the configured `output_mp3` path.

Temporary MP3 fragments are stored in `tmp/`. This directory is excluded from Git.

## Included example

`Fables_EN.srt` contains an English transcription of *The Crow and the Fox*:

- `SPEAKER_00`: narrator
- `SPEAKER_01`: fox
- `SPEAKER_02`: crow, reserved in the voice mapping even though the crow has no spoken line in this recording

## Project files

```text
.
├── str2tts.aws.py    Main translation and speech synthesis script
├── Fables_EN.srt     Speaker-labelled English subtitles
├── fables.opus       Original audio track
├── ffmpeg.exe        Local FFmpeg executable
├── ffprobe.exe       Local FFprobe executable
└── tmp/              Generated temporary audio fragments
```

## Notes

- Amazon Translate and Amazon Polly usage may incur AWS charges.
- A synthesized line can be longer than the original subtitle interval. The script compensates in subsequent gaps, but it does not time-stretch speech.
- The final output contains speech and silence only; it does not mix the dub with music or effects from the original media.
