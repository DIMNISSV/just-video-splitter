# Video Splitter & Merger

A simple command-line tool to split and merge video files without re-encoding, using FFmpeg.

## Installation

You need to have Python 3.8+ and FFmpeg installed and available in your system's PATH.

Install the tool directly from GitHub:

```bash
pip install git+https://github.com/dimnissv/just-video-splitter.git
```

## Usage

After installation, a new command `video-splitter` will be available in your terminal.

### Splitting a Video

#### By Size
Split `my_movie.mp4` into chunks of approximately 500MB:
```bash
video-splitter split my_movie.mp4 ./output_chunks --size 500M
```

#### By Duration
Split `my_movie.mp4` into 10-minute (600 seconds) chunks:
```bash
video-splitter split my_movie.mp4 ./output_chunks --duration 600
```

### Merging Chunks

Merge all fragments from a directory back into a single file:
```bash
video-splitter merge ./output_chunks merged_movie.mp4
```