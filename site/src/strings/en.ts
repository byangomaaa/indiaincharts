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
  dataNote: "Data as published by government sources. Not endorsed by any government body.",
  // content pages: labels with no data in them (every data-bearing heading and sentence comes from the facts texts)
  note: "Note: ",
  updated: "Updated",
  dash: "\u2014",
  rankSep: " \u00b7 ",
  shareH: "Share",
  summaryH: "Summary",
  methodH: "Source and method",
  relatedH: "Related questions",
  more: "More",
  cite: "Cite",
  copyCite: "Copy citation",
  methodology: "Methodology",
  methodologyHref: "/methodology/",
  sortHint: "Select a column name to sort.",
  showFewer: "Show fewer",
  measure: "Measure",
  copyLink: "Copy link",
  embed: "Embed",
  csvdl: "Download CSV",
  sharePre: "Share ",
  dlMenu: "Download or more",
  licence2: "Chart: IndiCharts, CC BY 4.0",
} as const;

// The ranking table's button (DataTable `more`): it lists the first 10 rows until pressed; n is the row count.
export const showAll = (n: number) => `Show all ${n} states and UTs`;

// What each share strip shares ("Share the map", "Download this chart as an image").
export const WHAT = { map: "the map", card: "this card", trend: "this chart", rank: "this chart", chart: "this chart", table: "this table" } as const;

export const SHARE_NETS: [string, string][] = [["wa", "WhatsApp"], ["ig", "Instagram"], ["li", "LinkedIn"], ["x", "X"]];

// The download menu (share.js fills it per picture from this template).
export const SHARE_MENU = {
  head: "Download as an image",
  sizes: [["1080x1350", "Portrait, 1080 × 1350", "LinkedIn and Instagram posts"],
          ["1200x675", "Landscape, 1200 × 675", "X, WhatsApp and link previews"],
          ["1080x1920", "Story, 1080 × 1920", "Instagram and WhatsApp status"]],
  more: "More",
  fb: "Share on Facebook", fbSub: "Shares the link; Facebook shows the page’s card",
  csv: "Copy CSV", csvSub: "Paste into a spreadsheet",
} as const;

// Calculator form labels.
export const CALC = { amount: "Amount (₹)", from: "From", to: "To", swap: "Swap dates", index: "Index", indexName: "CPI (MoSPI)", loadErr: "The price index could not be loaded. Check the connection and try again." } as const;

// Fixed copy of the home page and the site pages (text standard: no "we", no "our", no adjectives about ourselves).
export const CONTACT = {
  email: "contact@indicharts.com",
  emailLabel: "Email: ",
  issueLabel: "Report a data error: ",
  issueText: "GitHub issue form",
  issueUrl: "https://github.com/byangomaaa/indiaincharts/issues/new?template=data-error.yml",
} as const;

export const HOME = {
  title: "Indian state statistics, charted",
  meta: (n: number) => `Charts, tables and short summaries for ${n} states and union territories of India, with the source of every figure.`,
  lede: (n: number) => `Charts, tables and short summaries for ${n} states and union territories, with the source of every figure.`,
  mapAria: "Map of India: select a state or union territory to open its page",
  answersH: "Headline answers",
  statesH: (n: number) => `GDP of ${n} states and union territories`,
  tablesH: "Tables by state and year",
  tables: [{ label: "State-wise GDP of India", href: "/economy/gsdp/ranking/" }, { label: "State-wise per capita income of India", href: "/economy/per-capita-income/ranking/" },
           { label: "GDP base year of India", href: "/economy/gdp-base-year/" }],
  toolH: "Inflation calculator",
  toolText: "Convert an amount between two years with the Consumer Price Index.",
  toolLink: "Open the inflation calculator",
} as const;

// The explore line on the calculator and the site pages (Task 19: no dead ends). The two state-by-year
// tables, then both rankings.
export const EXPLORE = {
  label: "Explore:",
  links: [{ label: "State-wise GDP", href: "/economy/gsdp/ranking/" }, { label: "State-wise per capita income", href: "/economy/per-capita-income/ranking/" },
          { label: "Richest state", href: "/economy/richest-state/" },
          { label: "Poorest state", href: "/economy/poorest-state/" }],
} as const;

export const MAP_CREDIT = "Boundaries: Survey of India (Administrative Boundary Database, 1:1M), simplified by IndiCharts.";

export const EMBED = { title: "Chart", missing: "Chart not found.", failed: "The chart could not be loaded.", home: "Go to the home page" } as const;

// llms.txt: the paragraph around the data-derived list of publishers, and the section names (spec §4).
export const LLMS = {
  about: "IndiCharts is an independent project that turns published Indian government statistics into charts, tables and short summaries, one page per question, with the source of every figure.",
  licence: "Charts and text: IndiCharts, CC BY 4.0; the data keeps the terms of its source.",
  economy: "Economy",
  tools: "Tools",
} as const;
