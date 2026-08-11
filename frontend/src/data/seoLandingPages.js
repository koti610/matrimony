// Static config for SEO landing pages - generic, honest marketing copy
// (no fabricated stats/testimonials). Each drives a route at
// /communities/:slug and pre-fills search with the matching filter.
export const LANDING_PAGES = [
  { slug: "hyderabad-reddy-matrimony", city: "Hyderabad", caste: "Reddy", title: "Reddy Matrimony in Hyderabad" },
  { slug: "vijayawada-kamma-matrimony", city: "Vijayawada", caste: "Kamma", title: "Kamma Matrimony in Vijayawada" },
  { slug: "visakhapatnam-brahmin-matrimony", city: "Visakhapatnam", caste: "Brahmin", title: "Brahmin Matrimony in Visakhapatnam" },
  { slug: "guntur-kapu-matrimony", city: "Guntur", caste: "Kapu", title: "Kapu Matrimony in Guntur" },
  { slug: "warangal-telugu-matrimony", city: "Warangal", caste: null, title: "Telugu Matrimony in Warangal" },
  { slug: "hyderabad-telugu-matrimony", city: "Hyderabad", caste: null, title: "Telugu Matrimony in Hyderabad" },
  { slug: "nri-telugu-matrimony", city: null, caste: null, title: "NRI Telugu Matrimony", isNri: true },
];

export function findLandingPage(slug) {
  return LANDING_PAGES.find((p) => p.slug === slug) || null;
}
