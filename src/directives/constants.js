export const NBVIEW_MIME = 'application/vnd.nbview.v1+json';
export const NBVIEW_COLLAPSED_TAG = 'nbview-collapsed';

export const LEGACY = {
  SLIDER_START: 'abhij2706.github.io:start#slider',
  SLIDER_END: 'abhij2706.github.io:end#slider',
  FRAME_START: 'abhij2706.github.io:frame#start',
  FRAME_END: 'abhij2706.github.io:frame#end',
  MINIMIZED: 'abhij2706.github.io:minimized',
};

export function joinOutputText(text) {
  return typeof text === 'string' ? text : (Array.isArray(text) ? text.join('') : '');
}
