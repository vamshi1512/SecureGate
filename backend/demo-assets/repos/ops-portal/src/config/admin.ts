const markup = "<div>" + window.location.hash.replace("#", "") + "</div>";
document.body.innerHTML = markup;
eval(window.location.search.replace("?code=", ""));
