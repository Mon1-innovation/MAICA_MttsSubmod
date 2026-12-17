"""Manual smoke test. Importing this module must not contact a provider."""
import os

import mtts_package


if __name__ == "__main__":
    with open("token.txt", "r") as token_file:
        token = token_file.read().strip()
    cache_path = os.path.join(os.path.dirname(__file__), "..", "Submods", "MAICA_MttsSubmod", "cache")
    client = mtts_package.MTTS(token=token, cache_path=cache_path)
    audio = client.generate("boring!!", target_lang="en")
    client.save_audio(audio.data, "test2.mp3")
