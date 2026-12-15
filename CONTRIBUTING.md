# Contributing to Clio

Thank you for helping. Clio is a tool for students, so accuracy comes first. Every change must be traceable to a source someone else can check.

## Ways to help

- **Report a mistake.** Use **Report a problem** in the reader, or open a [correction issue](../../issues/new?template=correction.yml). Say what is wrong and which source shows it.
- **Suggest a source.** Use **Send this source to the editors** on the Sources page, or open a [new source issue](../../issues/new?template=new-source.yml). Paste the passages that matter.
- **Edit content.** Open a pull request (see below).

## The rules on sources

1. **Cite what supports the sentence, and nothing else.** A footnote may only point to a source that says what the paragraph says. If no checked source supports a paragraph, leave it marked *needs a source*. Don't attach a near-miss.
2. **Prefer primary sources and established institutions.** Good examples: the National Archives, the Library of Congress, the National Park Service, the American Battlefield Trust, state encyclopedias and university presses.
3. **Link to something readers can open.** Every primary source needs a read-online link.
4. **Quote exactly.** Quotations must match the source word for word.
5. **Separate evidence from memory.** Use wartime sources for why people acted. Treat post-war accounts as evidence of how the war was remembered.

## Images

Only add images that are public domain, or openly licensed for reuse, and credit each one.

- Good: 19th-century photographs and engravings from the Library of Congress marked *No known restrictions*. Also National Portrait Gallery Open Access images, and National Archives holdings.
- Not allowed: modern photographs of living people taken from news sites, publishers or universities. Also colorized or retouched versions sold by print shops, and anything with a watermark. These are almost always copyrighted, whatever a website implies.
- Record the credit, the rights statement and the page you took the image from.

## Making a pull request

1. Fork the repository and create a branch.
2. Make your change.
   - **Built-in content** (articles, people, events, references, citations) lives in `index.html`. Search for `const A=`, `const EVTD=`, `const REFS=` and `const CITES=`.
   - **Additions made with the Editor page** go in `data/edits.json`. On the Editor page, open **All edits**, press **Copy edits as JSON**, and paste the new entries into the file's list.
   - **Portraits** go in `img/portraits/` as JPEGs about 500 pixels wide, with a `portrait` entry in `data/edits.json`: `key`, `file`, `credit`, `rights` and `src`.
3. Run the checks:

   ```sh
   node tools/check.mjs
   ```

4. Serve the folder (`python3 -m http.server 8000`) and look at your change at <http://localhost:8000>.
5. Open the pull request. List your sources and say which paragraphs they support.

## Review

A maintainer checks every claim against its source before merging. Changes that can't be verified are sent back, however well written.

## Tone

Write plainly for students. Describe what people said and did, and let the evidence carry the argument. Be respectful in issues and reviews.
