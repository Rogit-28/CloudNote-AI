/**
 * Wiki-style `[[page title]]` link utilities.
 *
 * Provides:
 *   - `detectLinkPattern`  — checks whether the caret is inside a `[[…]]` trigger
 *   - `resolveLink`        — maps a page title to a page ID via the API
 *   - `insertLink`         — replaces the `[[query]]` text in the DOM node with a
 *                            rendered anchor element
 */

export interface PageRef {
  id: string;
  title: string;
  workspaceId: string;
}

/**
 * Detect whether the text immediately before `cursorOffset` contains an
 * unresolved `[[…` pattern.  Returns the partial query or null.
 */
export function detectLinkPattern(
  text: string,
  cursorOffset: number
): string | null {
  const before = text.slice(0, cursorOffset);
  const match = before.match(/\[\[([^\][]*)$/);
  return match ? match[1] : null;
}

/**
 * Search for pages by title within a workspace.
 * Calls the CloudNote REST API.
 */
export async function searchPages(
  workspaceId: string,
  query: string,
  signal?: AbortSignal
): Promise<PageRef[]> {
  if (!query.trim()) return [];
  try {
    const params = new URLSearchParams({ q: query });
    const res = await fetch(
      `/api/v1/workspaces/${workspaceId}/pages/search?${params}`,
      { signal }
    );
    if (!res.ok) return [];
    const data = await res.json() as { pages: PageRef[] };
    return data.pages ?? [];
  } catch {
    return [];
  }
}

/**
 * Replace the `[[query]]` text in `container` (a contenteditable element)
 * with a rendered `<a>` link pointing to the resolved page.
 *
 * Relies on the browser Selection API to locate and replace the trigger text.
 */
export function insertPageLink(
  container: HTMLElement,
  page: PageRef
): void {
  const sel = window.getSelection();
  if (!sel || sel.rangeCount === 0) return;

  const range = sel.getRangeAt(0);
  const node = range.startContainer;
  if (node.nodeType !== Node.TEXT_NODE) return;

  const text = node.textContent ?? '';
  const offset = range.startOffset;

  // Find the start of the [[query pattern.
  const before = text.slice(0, offset);
  const triggerMatch = before.match(/\[\[([^\]]*)$/);
  if (!triggerMatch) return;

  const triggerStart = before.lastIndexOf('[[');
  // Delete from triggerStart to the end of the closing ]] (if present) or cursor.
  const afterCursor = text.slice(offset);
  const closingMatch = afterCursor.match(/^[^\]]*\]\]/);
  const deleteEnd = closingMatch ? offset + closingMatch[0].length : offset;

  // Build the replacement anchor.
  const anchor = document.createElement('a');
  anchor.href = `/workspaces/${page.workspaceId}/pages/${page.id}`;
  anchor.dataset.pageId = page.id;
  anchor.className = 'page-link';
  anchor.textContent = `[[${page.title}]]`;
  anchor.contentEditable = 'false';

  // Replace text with anchor via Range manipulation.
  const replaceRange = document.createRange();
  replaceRange.setStart(node, triggerStart);
  replaceRange.setEnd(node, deleteEnd);
  replaceRange.deleteContents();
  replaceRange.insertNode(anchor);

  // Move caret after the inserted link.
  const newRange = document.createRange();
  newRange.setStartAfter(anchor);
  newRange.collapse(true);
  sel.removeAllRanges();
  sel.addRange(newRange);
}
