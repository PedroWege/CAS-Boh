# CAS_boh

A fork of [X8J's Content-Aware-Scale](https://github.com/X8J/Content-Aware-Scale), created by PedroBoh for personal use and for anyone who may find it useful.

CAS_boh applies the **Content-Aware Scale** effect to videos using the **seam carving** algorithm. It processes the video frame by frame and is particularly useful for creative edits and meme-making.

## Features

- Content-aware video resizing with independent horizontal and vertical scale factors.
- Optional visual vibrato on the **X (horizontal)** and **Y (vertical)** axes.
- Optional audio vibrato.
- Original audio is included in the output by default.
- Configurable audio encoding: AAC or stream copy.
- Multiprocessing and batch processing to make frame processing more efficient.
- A progress bar while frames are being processed.

## Requirements

- Python
- The Python packages listed in `requirements.txt`
- FFmpeg, if you want to keep the original audio (the default behavior)

The script was tested with Python 3.15.3 on Windows. Other Python versions and platforms may work, but have not necessarily been tested.

## Installation

### Windows

1. Install Python and make sure the option to add Python to `PATH` is enabled.
2. Clone this repository, or download `cas_boh.py` and `requirements.txt`.
3. Open Command Prompt and navigate to the folder containing the downloaded files.
4. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

5. Make sure FFmpeg is installed and available through `PATH` if you want to preserve the input video's audio.

### Linux

Python is available by default on many Linux distributions. If it is not installed, follow the instructions for your distribution.

It is recommended to use a virtual environment so the project's dependencies do not interfere with system-wide Python packages.

1. Create a virtual environment:

   ```bash
   python -m venv ~/venv
   ```

2. Clone this repository, or download `cas_boh.py` and `requirements.txt`.
3. Open a terminal and navigate to the folder containing the downloaded files.
4. Install the required packages using the virtual environment's `pip`:

   ```bash
   ~/venv/bin/pip install -r requirements.txt
   ```

5. Make sure FFmpeg is installed and available through `PATH` if you want to preserve the input video's audio.

To run the script, use the Python executable inside the virtual environment:

```bash
~/venv/bin/python cas_boh.py input.mp4 output.mp4
```

## Usage

The general command format is:

```bash
python cas_boh.py input_video output_video [options]
```

For example:

```bash
python cas_boh.py opening.mp4 output.mp4 --sx 0.5 --sy 0.5 --audio-vib
```

This command processes `opening.mp4`, scales it to 50% of its original width and height using content-aware scaling, applies audio vibrato, and saves the result as `output.mp4`.

### Example with visual and audio vibrato

The following command was used to create the example output `Output 2.1.mp4`:

```bash
python cas_boh.py opening.mp4 output.mp4 \\
    --sx 0.5 \\
    --sy 0.5 \\
    --video-vib-x \\
    --video-vib-x-fr 3 \\
    --video-vib-y \\
    --video-vib-y-st 50 \\
    --audio-vib \\
    --audio-vib-fr 4
```

In this example:

- The video is scaled to 50% of its original width and height.
- Horizontal visual vibrato is enabled, with its frequency set to 3 Hz.
- Vertical visual vibrato is enabled, with its strength set to 50%.
- Audio vibrato is enabled, with its frequency set to 4 Hz.
- Any vibrato settings not specified use their default values.

## Command-line options

Run the following command to display the help information:

```bash
python cas_boh.py --help
```

### Input and output

| Argument | Description |
| --- | --- |
| `input_video` | Path to the input video. |
| `output_video` | Path for the output MP4 file. |

### Scaling

| Argument | Description |
| --- | --- |
| `--sx SX` | Horizontal scale factor. Default: `1.0`. |
| `--sy SY` | Vertical scale factor. Default: `1.0`. |

A value of `0.5` reduces the corresponding dimension to 50% of its original size. A value of `1.0` keeps that dimension unchanged.

### Processing

| Argument | Description |
| --- | --- |
| `--workers WORKERS` | Number of worker processes. By default, the script uses the number of available CPU cores minus one. |
| `--batch BATCH` | Number of frames submitted in each batch. By default, this is twice the number of workers. |

### Audio

| Argument | Description |
| --- | --- |
| `--no-audio` | Do not include the original audio in the output. |
| `--audio-codec {aac,copy}` | Audio encoding mode. `aac` re-encodes the audio for compatibility; `copy` copies the original audio stream without re-encoding. Default: `aac`. |
| `--audio-vib` | Enable vibrato on the original audio. |
| `--audio-vib-fr AUDIO_VIB_FR` | Audio vibrato frequency in Hz. Default: `3`. |
| `--audio-vib-depth AUDIO_VIB_DEPTH` | Audio vibrato depth, from `0` to `1`. Default: `1`. |

**Note:** Audio vibrato requires audio re-encoding. It cannot be used with `--audio-codec copy`. Use the default AAC mode when applying audio vibrato.

### Visual vibrato

Visual vibrato changes the intermediate frame dimensions over time before the frame is resized to the final output dimensions. The X and Y axes can be enabled and configured independently.

| Argument | Description |
| --- | --- |
| `--video-vib-x` | Enable horizontal visual vibrato (X axis). |
| `--video-vib-x-st VIDEO_VIB_X_ST` | Horizontal vibrato strength, as a percentage. Default: `20%`. |
| `--video-vib-x-fr VIDEO_VIB_X_FR` | Horizontal vibrato frequency in Hz. Default: `0.5`. |
| `--video-vib-y` | Enable vertical visual vibrato (Y axis). |
| `--video-vib-y-st VIDEO_VIB_Y_ST` | Vertical vibrato strength, as a percentage. Default: `20%`. |
| `--video-vib-y-fr VIDEO_VIB_Y_FR` | Vertical vibrato frequency in Hz. Default: `0.5`. |

You can enable either axis on its own, or enable both at the same time. The strength and frequency settings are independent for each axis.

## Changelog

### CAS_boh 2.1

- Added vertical visual vibrato on the Y axis. Previously, visual vibrato was available only on the horizontal X axis.

### CAS_boh 2.0 — The Sound Update

- Added audio output by default. The original audio is muxed into the processed video using FFmpeg and AAC encoding.
- Added `--no-audio` to disable audio output.
- Added `--audio-codec {aac,copy}` to choose between AAC encoding and copying the original audio stream.
- Added optional audio vibrato with `--audio-vib`.
- Added optional visual vibrato with `--video-vib-x` and `--video-vib-y`.
- Audio vibrato requires audio re-encoding and is therefore unavailable when `--audio-codec copy` is selected.
- Improved processing efficiency and memory use:
  - Frames are processed in batches using multiprocessing.
  - Completed work can be collected as it becomes available, while `imap` preserves frame order for correct playback.
  - The first frame is processed only once.
  - The default worker count is the number of available CPU cores minus one, leaving some processing capacity available for other applications.
  - The batch size can be adjusted with `--batch`.
- Improved frame-rate handling by preserving the video's reported FPS, including fractional rates such as 29.97 FPS. This is important for keeping audio and video synchronized.
- Improved error handling and diagnostic messages.

### CAS_boh 1.0

- Added a progress bar using `tqdm`.
- Changed the default worker count to use the available CPU threads.
- Cleaned up command-line output and messages.

## Original project

CAS_boh is based on [X8J's Content-Aware-Scale](https://github.com/X8J/Content-Aware-Scale).

### What is Content-Aware Scale?

Content-Aware Scaling was introduced in Photoshop CS4. Unlike conventional resizing, which scales all pixels uniformly, content-aware scaling attempts to preserve important visual elements by changing less visually significant areas more aggressively.

This project applies the technique to video by processing its frames individually, making it possible to create a content-aware scaling effect without using Photoshop.

### Before and after

![Before and after comparison](https://github.com/X8J/py-content-aware-scale/blob/main/before%20and%20after.png?raw=true)

## Possible future improvements

- Explore GPU processing through OpenCL.
- Develop a user interface or integration with After Effects.
