/* Chittagong Rural Eye Hospital & Phaco Center
   Developer: DARK IBRAHIM
   No personal data is stored by this website. Appointment requests are sent by the patient through WhatsApp. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  /* Mobile navigation */
  var toggle = document.getElementById("navToggle");
  var nav = document.getElementById("mainNav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "মেনু বন্ধ করুন" : "মেনু খুলুন");
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && nav.classList.contains("open")) {
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.setAttribute("aria-label", "মেনু খুলুন");
        toggle.focus();
      }
    });
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* Active section highlighting */
  var links = Array.prototype.slice.call(document.querySelectorAll(".main-nav a[href^='#']"));
  if ("IntersectionObserver" in window && links.length) {
    var byId = {};
    links.forEach(function (link) { byId[link.getAttribute("href").slice(1)] = link; });
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting && byId[entry.target.id]) {
          links.forEach(function (l) { l.classList.remove("active"); });
          byId[entry.target.id].classList.add("active");
        }
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    links.forEach(function (link) {
      var section = document.getElementById(link.getAttribute("href").slice(1));
      if (section) observer.observe(section);
    });
  }


  /* Subtle reveal on scroll (respects reduced motion via CSS) */
  var revealItems = document.querySelectorAll(".reveal, .card, .doctor-card");
  if ("IntersectionObserver" in window && revealItems.length) {
    var revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          revealObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });
    revealItems.forEach(function (el) { el.classList.add("reveal"); revealObserver.observe(el); });
  } else {
    revealItems.forEach(function (el) { el.classList.add("in"); });
  }

  /* Accessible FAQ accordion */
  document.querySelectorAll(".faq-item").forEach(function (item) {
    var button = item.querySelector(".faq-q");
    if (!button) return;
    button.addEventListener("click", function () {
      var open = item.classList.toggle("open");
      button.setAttribute("aria-expanded", String(open));
    });
  });

  /* Appointment form: builds a WhatsApp message for the patient to send.
     Nothing is stored or sent by this website itself. */
  var form = document.getElementById("appointmentForm");
  if (form) {
    var status = document.getElementById("formStatus");
    var phonePattern = /^[+]?[\d\s-]{7,17}$/;
    var dateInput = document.getElementById("preferredDate");
    if (dateInput) {
      var today = new Date();
      var iso = today.getFullYear() + "-" +
        String(today.getMonth() + 1).padStart(2, "0") + "-" +
        String(today.getDate()).padStart(2, "0");
      dateInput.min = iso;
    }

    function validateField(input) {
      var field = input.closest(".field");
      var value = input.value.trim();
      var valid = value.length > 0;
      if (valid && input.type === "tel") valid = phonePattern.test(value);
      if (field) field.classList.toggle("invalid", !valid);
      input.setAttribute("aria-invalid", String(!valid));
      return valid;
    }

    function selectedText(id) {
      var el = document.getElementById(id);
      if (!el || el.selectedIndex < 0) return "";
      return el.options[el.selectedIndex].text.trim();
    }

    form.querySelectorAll("[required]").forEach(function (input) {
      input.addEventListener("blur", function () { validateField(input); });
      input.addEventListener("change", function () { validateField(input); });
      input.addEventListener("input", function () {
        var field = input.closest(".field");
        if (field && field.classList.contains("invalid")) validateField(input);
      });
    });

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var allValid = true;
      var firstInvalid = null;
      form.querySelectorAll("[required]").forEach(function (input) {
        if (!validateField(input)) {
          allValid = false;
          if (!firstInvalid) firstInvalid = input;
        }
      });
      status.classList.add("show");
      if (!allValid) {
        status.textContent = "লাল চিহ্ন দেওয়া ঘরগুলো ঠিক করে আবার চেষ্টা করুন।";
        if (firstInvalid) firstInvalid.focus();
        return;
      }
      var name = document.getElementById("patientName").value.trim();
      var phone = document.getElementById("patientPhone").value.trim();
      var doctor = selectedText("doctorSelect");
      var service = selectedText("serviceSelect");
      var date = document.getElementById("preferredDate").value;
      var note = document.getElementById("patientNote").value.trim();
      var lines = [
        "আসসালামু আলাইকুম। আমি অ্যাপয়েন্টমেন্টের অনুরোধ করতে চাই।",
        "রোগীর নাম: " + name,
        "মোবাইল নম্বর: " + phone,
        "ডাক্তার: " + doctor,
        "সেবা: " + service,
        "পছন্দের তারিখ: " + date
      ];
      if (note) lines.push("বিশেষ কথা: " + note);
      lines.push("অনুগ্রহ করে অ্যাপয়েন্টমেন্ট নিশ্চিত করে জানাবেন।");
      var url = "https://wa.me/8801618834235?text=" + encodeURIComponent(lines.join("\n"));
      var opened = window.open(url, "_blank");
      if (opened) { try { opened.opener = null; } catch (e) { /* cross-origin guard */ } }
      status.textContent = "";
      var msg = document.createElement("span");
      msg.textContent = opened
        ? "হোয়াটসঅ্যাপ খুলেছে। সেখানে লেখাটি দেখে পাঠিয়ে দিন। অ্যাপয়েন্টমেন্ট নিশ্চিত হবে হাসপাতালের উত্তর পাওয়ার পর। "
        : "হোয়াটসঅ্যাপ নিজে থেকে খোলেনি। নিচের লিংকে চাপ দিয়ে পাঠিয়ে দিন। অ্যাপয়েন্টমেন্ট নিশ্চিত হবে হাসপাতালের উত্তর পাওয়ার পর। ";
      status.appendChild(msg);
      if (!opened) {
        var link = document.createElement("a");
        link.href = url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = "হোয়াটসঅ্যাপে অনুরোধ পাঠান";
        status.appendChild(link);
      }
    });
  }
})();
