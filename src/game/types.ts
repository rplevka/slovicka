export interface Word {
  id: string;
  label: string;
  kind?: string;
  wordType?: string;
  lemma?: string;
  oppositeId?: string;
  prompt?: string;
  promptVariants?: string[];
  descriptions: string[];
  fact?: string;
  correct?: string;
  reveal?: string;
  subject?: string;
  composition?: string;
  visualConflicts?: string[];
  animation?: string;
  placeholderIcon?: string;
  placeholderColor?: string;
}

export interface UiLine {
  id: string;
  text: string;
}

export interface Category {
  id: string;
  name: string;
  intro: string;
  hint?: string;
  icon?: string;
}

export interface TopicSummary {
  id: string;
  name: string;
  hint: string;
  icon: string;
  sampleImage?: string;
  image?: string;
  content: string;
}

export interface ContentFile {
  version: number;
  category: Category;
  revealTemplate: string;
  correctTemplate?: string;
  words: Word[];
  ui: UiLine[];
}

export interface AssetEntry {
  id: string;
  file?: string | null;
  hash?: string | null;
  duration?: number | null;
  status?: string;
  expectedFile?: string | null;
  text?: string;
}

export interface AssetManifest {
  generatedAt?: string;
  items: AssetEntry[];
}

export interface GameContent {
  category: Category;
  revealTemplate?: string;
  correctTemplate?: string;
  words: Word[];
  ui: Record<string, string>;
  audio: Record<string, string>;
  images: Record<string, string>;
}
