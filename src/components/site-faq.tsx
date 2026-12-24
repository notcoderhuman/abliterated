import { Faq, type FaqItem } from "./ui/faq";
const items: FaqItem[] = [
  {
    id: "project",
    question: "What is Abliterated Forge?",
    answer:
      "An open-source, hardware-aware discovery catalogue connecting documented abliterated checkpoints to real weight configurations and conservative hardware estimates.",
  },
  {
    id: "evidence",
    question: "How is evidence reviewed?",
    answer:
      "Verified entries need independent checkpoint-specific evidence. Publisher-claimed entries rely on the publisher's description; unverified candidates are excluded from public recommendations.",
  },
  {
    id: "estimates",
    question: "Is the memory estimate a guarantee?",
    answer:
      "No. It is an initial calculation, not a promise. Supported decoder-only GGUF models in llama.cpp have an initial estimator; other formats and unknown devices return Unknown.",
  },
  {
    id: "privacy",
    question: "Does my hardware setup leave this device?",
    answer:
      "Hardware analysis runs in your browser. Saving a setup is an explicit action and stores it only on this device.",
  },
  {
    id: "contribute",
    question: "How can I contribute?",
    answer:
      "Bring a source, a reproducible measurement, or a careful correction. See the Contribute page for what to include.",
  },
];
export function SiteFaq() {
  return (
    <section className="site-faq" aria-labelledby="faq-heading">
      <h2 id="faq-heading">Frequently asked questions</h2>
      <div data-not-typeset>
        <Faq items={items} defaultValue="project" accent="#a93d18" />
      </div>
      <p className="faq-credit">
        FAQ component by <a href="https://www.rareui.com">Rare UI</a>
      </p>
    </section>
  );
}
