// Interface text: the fixed labels Astro places. Every sentence about data comes from the facts files instead.
export const SITE_NAME = "IndiCharts";
export const ORIGIN = "https://indicharts.com";

// Topics with a page in this release (the prototype's other topics return when their pages exist).
export const NAV: { label: string; href: string; section: string }[] = [
  { label: "Economy", href: "/economy/richest-state/", section: "/economy/" },
  { label: "Prices", href: "/tools/inflation-calculator/", section: "/tools/" },
];

export const FOOTER_LINKS: { label: string; href: string }[] = [
  { label: "About", href: "/about/" },
  { label: "Contact", href: "/contact/" },
  { label: "Methodology", href: "/methodology/" },
  { label: "Corrections", href: "/corrections/" },
  { label: "Privacy", href: "/privacy/" },
  { label: "Terms", href: "/terms/" },
];

export const S = {
  navLabel: "Topics",
  theme: "Switch theme",
  crumbs: "Breadcrumb",
  toc: "On this page",
  ad: "Advertisement",
  footerLabel: "Site pages",
  licencePre: "Charts and text: IndiCharts, ",
  licence: "CC BY 4.0",
  licenceUrl: "https://creativecommons.org/licenses/by/4.0/",
  dataNote: "Data from official sources, as published. Not endorsed by any government body.",
  comingSoon: "Indian government statistics, as charts. Coming soon.",
} as const;
