import unittest
from unittest.mock import MagicMock, patch

import numpy as np

from edubot import answers, audio


class AppTests(unittest.TestCase):
    @patch("edubot.audio.sr.Recognizer")
    @patch("edubot.audio.sd.wait")
    @patch("edubot.audio.sd.rec")
    @patch("edubot.audio.sd.query_devices")
    def test_recording_to_google(self, devices, rec, wait, recognizer):
        devices.return_value = {"default_samplerate": 48000}
        rec.return_value = np.zeros((240000, 1), dtype=np.int16)
        recognizer.return_value.recognize_google.return_value = "hello"
        self.assertEqual(audio.record_question(), "hello")
        rec.assert_called_once_with(240000, samplerate=48000, channels=1, dtype="int16")
        wait.assert_called_once()
        recorded = recognizer.return_value.recognize_google.call_args.args[0]
        self.assertEqual(recorded.sample_rate, 48000)
        self.assertEqual(recorded.sample_width, 2)

    @patch("edubot.answers.genai.Client")
    def test_gemini_is_single_request_and_closes(self, client):
        client.return_value.models.generate_content.return_value = MagicMock(text="answer")
        self.assertEqual(answers.answer_question("What is Earth?", "test-key"), "answer")
        self.assertEqual(client.return_value.models.generate_content.call_args.kwargs["contents"],
                         "What is Earth?")
        client.return_value.close.assert_called_once()

    def test_calculator_without_key(self):
        self.assertEqual(answers.answer_question("/calc 2+2", ""), "4")
        self.assertIn("Gemini key", answers.answer_question("Hello", ""))
