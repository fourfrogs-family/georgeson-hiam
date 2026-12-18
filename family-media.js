/* A direct viewer for the scoped Georgeson–Hiam media transfer. */
(() => {
  const keys = new Set('aisu3fzmzq b8yvksch4e fv2s72pi9v pi8i6ke4c4 y86j3fn3d4 9twb4mridi ei7zgmpehm mkcjwp77bd n9t83cucnt qjhj8hkx2n snzgb7883v'.split(' '));
  const prefix = '/georgeson-hiam/';
  const bucket = 'gh-family-media';
  const status = document.querySelector('#status');
  const content = document.querySelector('#content');
  const signIn = document.querySelector('#signin');
  let imageUrl;

  function objectFor(input) {
    const path = input.startsWith(prefix) ? input.slice(prefix.length) : input;
    const match = /^(?:(thumbs|frames|web|transcripts)\/)?img-([a-z0-9]{10})\.jpg(?:\.json)?$/.exec(path);
    if (!match || !keys.has(match[2])) return null;
    const name = 'img-' + match[2] + '.jpg';
    if (match[1] === 'transcripts') return 'transcript--' + name + '.json';
    return match[1] ? match[1] + '--' + name : name;
  }

  function clear() {
    if (imageUrl) URL.revokeObjectURL(imageUrl);
    imageUrl = undefined;
    content.replaceChildren();
  }

  function deny(message) {
    clear();
    status.textContent = message;
  }

  async function load() {
    clear();
    const object = objectFor(new URLSearchParams(location.search).get('path') || '');
    if (!object) return deny('This family media link is unavailable.');
    const { data: { session } } = await FFF.sb.auth.getSession();
    if (!session) {
      signIn.hidden = false;
      return deny('Sign in with an approved Georgeson–Hiam family account to open this file.');
    }
    signIn.hidden = true;

    const endpoint = FFF.url + '/storage/v1/object/authenticated/' + bucket + '/' + encodeURIComponent(object);
    const response = await fetch(endpoint, {
      headers: { apikey: FFF.key, Authorization: 'Bearer ' + session.access_token },
      cache: 'no-store',
      credentials: 'omit',
      referrerPolicy: 'no-referrer'
    });
    if (!response.ok) return deny('This file is unavailable to the signed-in account.');

    if (object.endsWith('.json')) {
      const paragraphs = await response.json();
      if (!Array.isArray(paragraphs) || paragraphs.some(p => typeof p !== 'string')) {
        return deny('This transcript is unavailable.');
      }
      for (const paragraph of paragraphs) {
        const item = document.createElement('p');
        item.textContent = paragraph;
        content.append(item);
      }
    } else {
      const blob = await response.blob();
      if (blob.type !== 'image/jpeg') return deny('This image is unavailable.');
      imageUrl = URL.createObjectURL(blob);
      const image = document.createElement('img');
      image.alt = 'Family archive image';
      image.src = imageUrl;
      content.append(image);
    }
    status.textContent = 'Available to your family account.';
  }

  window.addEventListener('pagehide', clear);
  window.addEventListener('pageshow', () => load().catch(() => deny('The file could not be loaded. Try again.')));
  FFF.sb.auth.onAuthStateChange(event => {
    if (event === 'SIGNED_OUT') {
      signIn.hidden = false;
      deny('Sign in with an approved Georgeson–Hiam family account to open this file.');
    }
  });
})();
