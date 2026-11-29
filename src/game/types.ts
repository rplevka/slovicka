export interface Word {
  id: string;
  label: string;
  prompt: string;
  fact: string;
  subject?: string;
  composition?: string;
  visualConflicts?: string[];
  animation?: string;
  placeholderIcon?: string;
  placeholderColor?: string;
  hint?: string;
  promptVariants?: string[];
}

export interface UiLine {
  id: string;
  text: string;
}

export interface Category {
  id: string;
  name: string;
  intro: string;
  icon?: string;
}

export interface ContentFile {
  version: number;
  category: Category;
  revealTemplate: string;
  words: Word[];
  ui: UiLine[];
}

export interface AssetEntry {
  id: string;
  file?: string | null;
  duration?: number | null;
  status?: string;
  expectedFile?: string | null;
  text?: string;
}

export interface AssetManifest {
  items: AssetEntry[];
}

export interface GameContent {
  category: Category;
  words: Word[];
  ui: Record<string, string>;
  audio: Record<string, string>;
  images: Record<string, string>;
}
