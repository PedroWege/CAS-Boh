#CAS_boh 2.0 by PedroBoh 28/12/2026
import argparse
import math
import os
import shutil
import subprocess
import tempfile
import time
from multiprocessing import Pool, cpu_count

import cv2
from seam_carving import resize
from tqdm import tqdm


def process_frame(args):
    """Apply seam carving to one BGR frame. Kept at module scope for multiprocessing."""
    (frame, scale_x, scale_y, frame_index, fps,
     video_vibrato_x, video_vibrato_x_strength, video_vibrato_x_frequency,
     video_vibrato_y, video_vibrato_y_strength, video_vibrato_y_frequency,
     output_width, output_height) = args
    if frame is None or frame.size == 0:
        return None

    # Each axis independently modulates the intermediate seam-carved dimensions.
    frame_scale_x = scale_x
    if video_vibrato_x:
        phase_x = 2.0 * math.pi * video_vibrato_x_frequency * frame_index / fps
        frame_scale_x *= 1.0 + video_vibrato_x_strength * math.sin(phase_x)

    frame_scale_y = scale_y
    if video_vibrato_y:
        phase_y = 2.0 * math.pi * video_vibrato_y_frequency * frame_index / fps
        frame_scale_y *= 1.0 + video_vibrato_y_strength * math.sin(phase_y)

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    carved_width = max(1, round(frame.shape[1] * frame_scale_x))
    carved_height = max(1, round(frame.shape[0] * frame_scale_y))
    carved = resize(frame_rgb, (carved_width, carved_height))

    if carved is None or carved.size == 0:
        return None

    # VideoWriter requires every frame to have identical dimensions.
    if carved.shape[1] != output_width or carved.shape[0] != output_height:
        carved = cv2.resize(carved, (output_width, output_height), interpolation=cv2.INTER_LINEAR)
    return cv2.cvtColor(carved, cv2.COLOR_RGB2BGR)


def mux_audio(video_path, input_path, output_path, audio_codec="aac",
              audio_vibrato=False, audio_vibrato_frequency=5.0,
              audio_vibrato_depth=0.2):
    """Mux the original audio into the processed video, optionally applying vibrato."""
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise RuntimeError("FFmpeg não foi encontrado no PATH. Instale o FFmpeg para preservar o áudio.")

    if audio_vibrato and audio_codec == "copy":
        raise ValueError("O vibrato de áudio exige recodificação. Use --audio-codec aac.")

    command = [
        ffmpeg, "-y", "-i", video_path, "-i", input_path,
        "-map", "0:v:0", "-map", "1:a?",
        "-c:v", "copy",
    ]

    if audio_vibrato:
        command += [
            "-af",
            f"vibrato=f={audio_vibrato_frequency}:d={audio_vibrato_depth}",
        ]

    command += ["-c:a", audio_codec]
    if audio_codec == "aac":
        command += ["-b:a", "192k"]

    # Não usar -shortest: o áudio pode terminar antes do vídeo.
    command += ["-map_metadata", "1", output_path]
    subprocess.run(command, check=True)


def process_video(input_path, output_path, scale_x=1.0, scale_y=1.0,
                  workers=None, batch_size=None, keep_audio=True,
                  audio_codec="aac",
                  video_vibrato_x=False, video_vibrato_x_strength=3,
                  video_vibrato_x_frequency=0.5,
                  video_vibrato_y=False, video_vibrato_y_strength=3,
                  video_vibrato_y_frequency=0.5,
                  audio_vibrato=False, audio_vibrato_frequency=5.0,
                  audio_vibrato_depth=0.2):
    video_vibrato_x_strength /= 100
    video_vibrato_y_strength /= 100
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Vídeo de entrada não encontrado: {input_path}")
    if scale_x <= 0 or scale_y <= 0:
        raise ValueError("scale_x e scale_y precisam ser maiores que zero.")
    if not 0 <= video_vibrato_x_strength < 1:
        raise ValueError("video_vibrato_x_strength precisa estar entre 0% (inclusive) e 100% (exclusive).")
    if not 0 <= video_vibrato_y_strength < 1:
        raise ValueError("video_vibrato_y_strength precisa estar entre 0% (inclusive) e 100% (exclusive).")
    if video_vibrato_x and video_vibrato_x_frequency <= 0:
        raise ValueError("video_vibrato_x_frequency precisa ser maior que zero.")
    if video_vibrato_y and video_vibrato_y_frequency <= 0:
        raise ValueError("video_vibrato_y_frequency precisa ser maior que zero.")
    if audio_vibrato:
        if not keep_audio:
            raise ValueError("Não é possível aplicar vibrato: o áudio foi desativado com --no-audio.")
        if audio_codec == "copy":
            raise ValueError("O vibrato de áudio exige recodificação. Use --audio-codec aac.")
        if audio_vibrato_frequency <= 0:
            raise ValueError("audio_vibrato_frequency precisa ser maior que zero.")
        if not 0 <= audio_vibrato_depth <= 1:
            raise ValueError("audio_vibrato_depth precisa estar entre 0 e 1.")

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError(f"Não foi possível abrir o vídeo: {input_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if not fps or fps <= 0:
        cap.release()
        raise RuntimeError("Não foi possível determinar o FPS do vídeo.")

    ret, first_frame = cap.read()
    if not ret:
        cap.release()
        raise RuntimeError("Não foi possível ler o primeiro frame do vídeo.")

    height, width = first_frame.shape[:2]
    new_width = max(1, round(width * scale_x))
    new_height = max(1, round(height * scale_y))
    print(f"Resolução original: {width}x{height} | Frames: {total_frames} | FPS: {fps:.3f}")
    print(f"Resolução de saída: {new_width}x{new_height}")
    if video_vibrato_x:
        print(f"Vibrato de vídeo X: ativado | intensidade: {video_vibrato_x_strength * 100:.1f}% | frequência: {video_vibrato_x_frequency:.2f} Hz")
    if video_vibrato_y:
        print(f"Vibrato de vídeo Y: ativado | intensidade: {video_vibrato_y_strength * 100:.1f}% | frequência: {video_vibrato_y_frequency:.2f} Hz")
    if audio_vibrato:
        print(f"Vibrato de áudio: ativado | profundidade: {audio_vibrato_depth:.2f} | frequência: {audio_vibrato_frequency:.2f} Hz")

    if workers is None:
        workers = max(1, cpu_count() - 1)
    workers = max(1, workers)
    if batch_size is None:
        batch_size = max(1, workers * 2)
    batch_size = max(1, batch_size)
    print(f"Workers: {workers} | Frames por lote: {batch_size}")

    output_path = os.path.abspath(output_path)
    output_dir = os.path.dirname(output_path) or os.getcwd()
    os.makedirs(output_dir, exist_ok=True)

    # Write a silent intermediate file; FFmpeg adds the original audio afterwards.
    if keep_audio:
        fd, silent_path = tempfile.mkstemp(suffix=".mp4", prefix="cas_silent_", dir=output_dir)
        os.close(fd)
        os.remove(silent_path)
    else:
        silent_path = output_path

    writer = cv2.VideoWriter(
        silent_path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (new_width, new_height),
    )
    if not writer.isOpened():
        cap.release()
        if keep_audio and os.path.exists(silent_path):
            os.remove(silent_path)
        raise RuntimeError(f"Não foi possível criar o arquivo de vídeo: {silent_path}")

    processed_count = 0
    start_time = time.time()

    try:
        # Process the first frame exactly once, then continue from the second frame.
        frame_args = (
            scale_x, scale_y, 0, fps,
            video_vibrato_x, video_vibrato_x_strength, video_vibrato_x_frequency,
            video_vibrato_y, video_vibrato_y_strength, video_vibrato_y_frequency,
            new_width, new_height,
        )
        first_result = process_frame((first_frame,) + frame_args)
        if first_result is None:
            raise RuntimeError("O seam carving falhou no primeiro frame.")
        writer.write(first_result)
        processed_count += 1

        def frame_batches():
            frame_index = 1
            while True:
                batch = []
                for _ in range(batch_size):
                    ok, frame = cap.read()
                    if not ok:
                        break
                    batch.append((
                        frame, scale_x, scale_y, frame_index, fps,
                        video_vibrato_x, video_vibrato_x_strength, video_vibrato_x_frequency,
                        video_vibrato_y, video_vibrato_y_strength, video_vibrato_y_frequency,
                        new_width, new_height,
                    ))
                    frame_index += 1
                if not batch:
                    break
                yield batch

        with Pool(processes=workers) as pool, tqdm(
            total=max(0, total_frames - 1), desc="Processando frames", unit="frame"
        ) as progress:
            for batch in frame_batches():
                # imap preserves frame order, which is required for correct playback.
                for result in pool.imap(process_frame, batch, chunksize=1):
                    if result is not None:
                        writer.write(result)
                        processed_count += 1
                    progress.update(1)

    finally:
        cap.release()
        writer.release()

    elapsed = time.time() - start_time
    avg_fps = processed_count / elapsed if elapsed > 0 else 0
    print(f"Frames processados: {processed_count}")
    print(f"Tempo de processamento: {elapsed:.2f}s | Média: {avg_fps:.2f} FPS")

    try:
        if keep_audio:
            mux_audio(
                silent_path, input_path, output_path, audio_codec,
                audio_vibrato, audio_vibrato_frequency, audio_vibrato_depth
            )
            print(f"Vídeo com áudio salvo em: {output_path}")
        else:
            print(f"Vídeo salvo em: {output_path}")
    finally:
        if keep_audio and os.path.exists(silent_path):
            os.remove(silent_path)


def main():
    parser = argparse.ArgumentParser(
        description="Content-aware scaling de vídeo usando seam carving. Ex: python CAS_boh.py --sx=0.5 --sy=0.5 --audio-vib input.mp4 output.mp4")
    parser.add_argument("input_video", help="Caminho do vídeo de entrada")
    parser.add_argument("output_video", help="Caminho do vídeo de saída (MP4)")
    parser.add_argument("--sx", type=float, default=1.0,
                        help="Fator de escala horizontal (padrão: 1.0)")
    parser.add_argument("--sy", type=float, default=1.0,
                        help="Fator de escala vertical (padrão: 1.0)")
    parser.add_argument("--workers", type=int, default=None,
                        help="Número de processos (padrão: núcleos disponíveis - 1)")
    parser.add_argument("--batch", type=int, default=None,
                        help="Frames por lote (padrão: 2 x workers)")
    parser.add_argument("--no-audio", action="store_true",
                        help="Não copiar o áudio do vídeo original")
    parser.add_argument("--audio-codec", choices=["aac", "copy"], default="aac",
                        help="AAC para compatibilidade ou copy para evitar recodificar o áudio")
    parser.add_argument("--video-vib-x", action="store_true",
                        help="Ativa o vibrato visual no eixo X (horizontal)")
    parser.add_argument("--video-vib-x-st", type=float, default=20,
                        help="Intensidade do vibrato visual X em porcentagem (padrão: 20%%)")
    parser.add_argument("--video-vib-x-fr", type=float, default=0.5,
                        help="Frequência do vibrato visual X em Hz (padrão: 0.5)")
    parser.add_argument("--video-vib-y", action="store_true",
                        help="Ativa o vibrato visual no eixo Y (vertical)")
    parser.add_argument("--video-vib-y-st", type=float, default=20,
                        help="Intensidade do vibrato visual Y em porcentagem (padrão: 20%%)")
    parser.add_argument("--video-vib-y-fr", type=float, default=0.5,
                        help="Frequência do vibrato visual Y em Hz (padrão: 0.5)")

    parser.add_argument("--audio-vib", action="store_true",
                        help="Ativa o vibrato no áudio original")
    parser.add_argument("--audio-vib-fr", type=float, default=3.0,
                        help="Frequência do vibrato no áudio em Hz (padrão: 3)")
    parser.add_argument("--audio-vib-depth", type=float, default=1,
                        help="Profundidade do vibrato no áudio, de 0 a 1 (padrão: 1)")

    args = parser.parse_args()
    process_video(
        args.input_video,
        args.output_video,
        args.sx,
        args.sy,
        workers=args.workers,
        batch_size=args.batch,
        keep_audio=not args.no_audio,
        audio_codec=args.audio_codec,
        video_vibrato_x=args.video_vib_x,
        video_vibrato_x_strength=args.video_vib_x_st,
        video_vibrato_x_frequency=args.video_vib_x_fr,
        video_vibrato_y=args.video_vib_y,
        video_vibrato_y_strength=args.video_vib_y_st,
        video_vibrato_y_frequency=args.video_vib_y_fr,
        audio_vibrato=args.audio_vib,
        audio_vibrato_frequency=args.audio_vib_fr,
        audio_vibrato_depth=args.audio_vib_depth,
    )


if __name__ == "__main__":
    # Required for multiprocessing on Windows and safe on other platforms.
    main()
