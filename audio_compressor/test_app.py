import pytest
from app import app
from pydub import AudioSegment
import io

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def create_dummy_audio(channels, filename):
    # Create a dummy audio segment
    duration = 1000  # 1 second
    sample_rate = 44100
    dummy_audio = AudioSegment.silent(duration=duration, frame_rate=sample_rate)

    # If stereo, make it stereo
    if channels == 2:
        dummy_audio = dummy_audio.set_channels(2)

    buffer = io.BytesIO()
    dummy_audio.export(buffer, format="mp3")
    buffer.seek(0)

    return (buffer, filename)

def test_compress_audio(client):
    # Create a dummy stereo audio file
    dummy_audio, _ = create_dummy_audio(2, 'test.mp3')
    audio_data = dummy_audio.getvalue()
    original_size = len(audio_data)

    # Send a POST request to the /compress endpoint
    response = client.post('/compress', data=audio_data, content_type='application/octet-stream')

    # Check that the response is valid
    assert response.status_code == 200
    assert response.mimetype == 'audio/mpeg'

    # Check that the compressed audio is smaller than the original
    compressed_size = len(response.data)
    assert compressed_size < original_size

    # Check that the compressed audio is mono
    compressed_audio = AudioSegment.from_file(io.BytesIO(response.data))
    assert compressed_audio.channels == 1
