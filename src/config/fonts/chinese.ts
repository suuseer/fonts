// Chinese fonts configuration
import type { FontConfig } from '@/types/config.js';

export const chineseFonts: Record<string, FontConfig> = {
  /**
   * I.Ming (one-dot Ming, standard punctuation build).
   *
   * Upstream ships two otherwise identical TTFs: `I.MingCP-*.ttf` centres
   * full-width punctuation inside the em box, while `I.Ming-*.ttf` places it
   * at the lower-left as in traditional Chinese typography. We download the
   * standard `I.Ming-*.ttf` and expose it as the 'I.Ming' CSS family. The
   * `imingcp` font ID is kept so the existing CDN URLs keep working.
   *
   * The build also runs `scripts/iming-charset-limit.py`, which trims rare
   * ideographs and keeps only GB2312 + Big5 Level 1 (plus all non-ideograph
   * characters), keeping the CSS at ~100 `@font-face` rules instead of ~350.
   */
  imingcp: {
    name: 'I.Ming',
    displayName: 'I.Ming',
    source: {
      type: 'github-release',
      owner: 'ichitenfont',
      repo: 'I.Ming',
      filePattern: 'I.Ming-{version}.ttf',
      url: 'https://github.com/ichitenfont/I.Ming',
    },
    license: {
      type: 'IPA Font License Agreement v1.0',
      url: 'https://github.com/ichitenfont/I.Ming/blob/master/LICENSE.md',
    },
    weight: 400,
    style: 'normal',
    subset: {
      type: 'size-based-chunks',
    },
    css: {
      srcFormat: "url('../fonts/{fontId}/{filename}') format('woff2')",
    },
  },
  lxgwwenkaitc: {
    name: 'LXGWWenKaiTC',
    displayName: 'LXGW WenKai TC',
    source: {
      type: 'github-release',
      owner: 'lxgw',
      repo: 'LxgwWenkaiTC',
      filePattern: 'LXGWWenKaiTC-Light.ttf',
      url: 'https://github.com/lxgw/LxgwWenkaiTC',
    },
    license: {
      type: 'SIL Open Font License 1.1',
      url: 'https://github.com/lxgw/LxgwWenkaiTC/blob/main/OFL.txt',
    },
    weight: 300,
    style: 'normal',
    subset: {
      type: 'size-based-chunks',
    },
    css: {
      srcFormat: "url('../fonts/{fontId}/{filename}') format('woff2')",
    },
  },
};
