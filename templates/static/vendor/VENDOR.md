# Vendored libraries of the chat page

The chat page loads **nothing from the internet** (see `ui/REQUIREMENTS_CHAT.md`, principle 7). These libraries are served by MIA itself
with fixed versions. They come unchanged from the npm packages below, with two exceptions: `.mjs` is renamed to `.js` (Python 3.10 does not
know the `.mjs` type, browsers refuse such module scripts) and the text of the trailing `sourceMappingURL` comment is removed (the map files are not shipped).

| Library | Version | License | File here | From the package | SHA-256 of the file | SHA-256 of the package |
|---|---|---|---|---|---|---|
| socket.io-client | 4.8.4 | MIT ([text](licenses/socket.io-client.LICENSE)) | `socket.io.esm.min.js` | `dist/socket.io.esm.min.js` | `e02987a957bc15536e625c917b02e0c907407b8fd04d647bfbb0265b8d2b4310` | `0b40f47a2e2fe81182785dfcd333156d854e50bc4a5f23e654de7d7f7b0c151b` |
| marked | 12.0.2 | MIT ([text](licenses/marked.LICENSE.md)) | `marked.esm.js` | `lib/marked.esm.js` | `fae1ea526332deb9fbf219fc3c9d504888351a1870c03f493cad856064c8c90e` | `6cfd2d09c6bce2541558a1547e5f3b9895ed743f0d287536ff2280e318e8a074` |
| DOMPurify | 3.5.1 | MPL-2.0 OR Apache-2.0 ([text](licenses/dompurify.LICENSE)) | `purify.es.js` | `dist/purify.es.mjs` | `73658ce95ed37dec18ba76275d5a087e0335ff40cd9d640179a69ed5711024cc` | `a13c474a366d6541480de303d81602ee7c5c2f1f4f343e8ccb0cc004a4e9e7ca` |

Packages: <https://registry.npmjs.org/socket.io-client/-/socket.io-client-4.8.4.tgz>, <https://registry.npmjs.org/marked/-/marked-12.0.2.tgz>, <https://registry.npmjs.org/dompurify/-/dompurify-3.5.1.tgz>

## Built into the files

The flaw check asks about these too. Versions of the parts of `socket.io.esm.min.js`: the source map of the npm package 4.8.4 holds the text
of each built-in source file; each was compared with the published npm packages (comment lines and indentation aside, 2026-12-24).

| File | Library | Version | Evidence |
|---|---|---|---|
| `socket.io.esm.min.js` | socket.io-parser | 4.2.7 | 3 source files equal 4.2.7; every release from 4.2.0 to 4.2.6 differs |
| `socket.io.esm.min.js` | engine.io-client | 6.6.7 | 13 source files equal 6.6.7; every release from 6.6.0 to 6.6.6 differs |
| `socket.io.esm.min.js` | engine.io-parser | 5.2.3 | 5 source files equal 5.2.3; every release from 5.2.0 to 5.2.2 differs |
| `socket.io.esm.min.js` | @socket.io/component-emitter | 3.1.1 | the one source file equals 3.1.1 and 3.1.2 (the lower one is named); 3.1.0 has no such file |
| `marked.esm.js` | none | – | the npm package has no dependencies |
| `purify.es.js` | none | – | the npm package names only an optional type-declaration package, no code |

The parts of `socket.io.esm.min.js` are MIT licensed, like the client.

## Updating

1. In an empty folder: `npm pack <name>@<version>` (npm verifies the registry checksum), unpack the tarball into its own folder.
2. Copy the file named in the table, apply the two changes above, update both tables (`sha256sum`), check the licenses.
   DOMPurify's `licenses/dompurify.LICENSE` is its `LICENSE` followed by its `LICENSE-MPL`.
3. Run `node --test tests/js/` and `python tests/test_chat_page.py`, and look at the page in a browser.
