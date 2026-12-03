/* Contribute form: composes a mailto to lily@remotecommons.com.
   At go-live this form moves to a Cloudflare form. No third-party form service. */
(function () {
  var form = document.querySelector("form[data-contribute]");
  if (!form) return;
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var val = function (name) {
      var field = form.elements[name];
      return field ? String(field.value || "").trim() : "";
    };
    var type = val("type") || "other";
    var subject = "Contribute to Remote Commons: " + type;
    var body = [
      "Type: " + type,
      "Name: " + val("name"),
      "Email: " + val("email"),
      "Link: " + val("link"),
      "",
      "Note:",
      val("note")
    ].join("\n");
    var href =
      "mailto:lily@remotecommons.com?subject=" +
      encodeURIComponent(subject) +
      "&body=" +
      encodeURIComponent(body);
    window.location.href = href;
  });
})();
