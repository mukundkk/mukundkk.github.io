// Click a photo to see it full screen; arrow keys or the side buttons move, Esc or a click outside closes.
(() => {
  const photos = [...document.querySelectorAll(".gallery img")];
  const box = document.querySelector(".lightbox");
  const img = box.querySelector("img");
  const caption = box.querySelector("p");
  let at = 0;

  const show = (i) => {
    at = (i + photos.length) % photos.length;
    img.src = photos[at].getAttribute("src");
    img.alt = photos[at].alt;
    caption.textContent = photos[at].nextElementSibling?.textContent ?? "";
  };

  photos.forEach((photo, i) => photo.addEventListener("click", () => { show(i); box.showModal(); }));
  box.querySelector(".close").addEventListener("click", () => box.close());
  box.querySelector(".prev").addEventListener("click", () => show(at - 1));
  box.querySelector(".next").addEventListener("click", () => show(at + 1));
  box.addEventListener("click", (event) => { if (event.target === box) box.close(); });
  box.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") show(at - 1);
    if (event.key === "ArrowRight") show(at + 1);
  });
  box.addEventListener("close", () => img.removeAttribute("src"));
})();
