/* At go-live this form posts to a Cloudflare form handler.
   This preview has no backend and must not reveal a contact address or use a third-party form service. */
(function () {
  var form = document.querySelector("form[data-contribute]");
  if (!form) return;

  var status = form.querySelector(".form-status");
  form.setAttribute("data-enhanced", "true");
  if (status) {
    status.hidden = true;
    status.textContent = "";
  }

  var params = new URLSearchParams(window.location.search);
  var raw = (params.get("type") || "").trim().toLowerCase().replace(/[_+]/g, "-");
  raw = raw.replace(/-/g, " ");
  var aliases = {
    "speaking": "Consulting or speaking",
    "consulting": "Consulting or speaking",
    "consulting or speaking": "Consulting or speaking",
    "data": "Data source",
    "data source": "Data source",
    "research": "Research or publication",
    "publication": "Research or publication",
    "research or publication": "Research or publication",
    "host my paper": "Host my paper",
    "paper": "Host my paper",
    "host": "Host my paper",
    "expert directory": "Expert directory",
    "expert": "Expert directory",
    "directory": "Expert directory",
    "sponsorship": "Sponsorship",
    "sponsor": "Sponsorship",
    "other": "Other"
  };
  var want = aliases[raw] || "";
  if (!want && raw) {
    var sel = form.elements.type;
    if (sel) {
      for (var i = 0; i < sel.options.length; i++) {
        if (sel.options[i].value.toLowerCase() === raw) want = sel.options[i].value;
      }
    }
  }
  if (want && form.elements.type) form.elements.type.value = want;

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (status) {
      status.hidden = false;
      status.textContent = "Thanks. This form is a preview and isn't sending messages yet.";
    }
  });
})();
