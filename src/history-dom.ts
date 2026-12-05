// Minimal DOM JSX factory for the existing non-React Vite product.
declare global {
  namespace JSX {
    type Element = HTMLElement;
    interface IntrinsicElements {
      article: { lang: string };
      section: Record<string, never>;
      h2: Record<string, never>;
      p: Record<string, never>;
      a: { href: string };
    }
  }
}
export function h(tag: string, attrs: Record<string,string>|null, ...children: (Node|string)[]): HTMLElement {
  const element = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs ?? {})) element.setAttribute(key, value);
  element.append(...children);
  return element;
}
