from flask import Flask, request, send_file
from pydub import AudioSegment
import io

app = Flask(__name__)

@app.route('/compress', methods=['POST'])
def compress_audio():
    if 'file' not in request.files:
        return 'No file part', 400

    file = request.files['file']

    if file.filename == '':
        return 'No selected file', 400

    if file:
        # Read the audio file from memory
        audio = AudioSegment.from_file(file)

        # Reduce sample rate
        audio = audio.set_frame_rate(16000)

        # Convert to mono
        audio = audio.set_channels(1)

        # Export the compressed audio to a memory buffer
        buffer = io.BytesIO()
        audio.export(buffer, format="mp3")
        buffer.seek(0)

        return send_file(
            buffer,
            mimetype="audio/mpeg",
            as_attachment=True,
            download_name="compressed_audio.mp3"
        )

if __name__ == '__main__':
    app.run(debug=True)
