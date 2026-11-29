import { Howl, Howler } from 'howler';

class AudioManager {
  private current: Howl | null = null;
  private muted = false;

  setMuted(muted: boolean): void {
    this.muted = muted;
    Howler.mute(muted);
    if (muted) this.stop();
  }

  isMuted(): boolean {
    return this.muted;
  }

  play(url?: string | null): Promise<void> {
    if (!url || this.muted) return Promise.resolve();
    this.stop();

    return new Promise((resolve) => {
      const sound = new Howl({
        src: [url],
        html5: true,
        volume: 0.9,
        onend: () => {
          this.clear(sound);
          resolve();
        },
        onstop: () => {
          this.clear(sound);
          resolve();
        },
        onloaderror: () => {
          this.clear(sound);
          resolve();
        },
        onplayerror: () => {
          this.clear(sound);
          resolve();
        },
      });
      this.current = sound;
      sound.play();
    });
  }

  async sequence(urls: Array<string | null | undefined>): Promise<void> {
    for (const url of urls) {
      if (this.muted) return;
      await this.play(url);
    }
  }

  stop(): void {
    if (!this.current) return;
    const sound = this.current;
    this.current = null;
    sound.stop();
    sound.unload();
  }

  private clear(sound: Howl): void {
    if (this.current !== sound) return;
    this.current = null;
    sound.unload();
  }
}

export const audio = new AudioManager();
