import { describe, expect, it } from 'vitest';

import { createSeededRng, shuffle } from './shuffle';

describe('shuffle', () => {
  it('keeps every item and is deterministic with a seed', () => {
    const items = ['a', 'b', 'c', 'd', 'e'];
    const first = shuffle(items, createSeededRng(42));
    const second = shuffle(items, createSeededRng(42));

    expect(first).toEqual(second);
    expect(new Set(first)).toEqual(new Set(items));
    expect(first).not.toEqual(items);
  });
});
