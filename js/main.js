/* =========================================================
   main.js —— 全站交互脚本
   功能：导航开合 / 滚动状态 / 滚动显现 / 数字动画 /
         节气筛选 / 知识测验 / 留言板 / 回到顶部
   说明：原生 JavaScript（ES6），无任何第三方依赖
   ========================================================= */
(function () {
  "use strict";

  /* ---------- 工具函数 ---------- */
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

  /** 转义用户输入，防止 XSS */
  function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  document.addEventListener("DOMContentLoaded", function () {

    /* ================= 0. 调试辅助：#y1200 直接定位到指定纵向偏移 ================= */
    var ym = /^#y(\d+)$/.exec(window.location.hash || "");
    if (ym) {
      window.scrollTo(0, parseInt(ym[1], 10));
    }
    /* 调试辅助：?flat=1 时跳过滚动显现动画，便于整页截图与打印；
       ?y=900 时用负外边距把页面整体上移，便于分段截图 */
    if (/[?&]flat=1/.test(window.location.search)) {
      var flatEls = document.querySelectorAll(".reveal");
      for (var fi = 0; fi < flatEls.length; fi++) {
        flatEls[fi].style.transition = "none";
        flatEls[fi].style.opacity = "1";
        flatEls[fi].style.transform = "none";
      }
      /* 数字直接落到最终值，避免截图时停在 0 */
      var nums = document.querySelectorAll("[data-count]");
      for (var ni = 0; ni < nums.length; ni++) {
        var el = nums[ni];
        var small = el.querySelector("small");
        el.textContent = el.getAttribute("data-count");
        if (small) {
          el.appendChild(small);
        }
      }
    }
    var qm = /[?&]y=(\d+)/.exec(window.location.search || "");
    if (qm) {
      document.documentElement.style.scrollBehavior = "auto";
      document.body.style.marginTop = "-" + parseInt(qm[1], 10) + "px";
    }
    if (/[?&]bare=1/.test(window.location.search)) {
      document.documentElement.classList.add("shot-bare");
    }

    /* ================= 1. 顶部导航：滚动状态 + 移动端开合 ================= */
    var header = $("#siteHeader");
    var backTop = $("#backTop");

    function onScroll() {
      var y = window.pageYOffset || document.documentElement.scrollTop;
      if (header) header.classList.toggle("is-scrolled", y > 20);
      if (backTop) backTop.classList.toggle("is-show", y > 480);
    }
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    var navToggle = $("#navToggle");
    var navList = $("#navList");
    if (navToggle && navList) {
      navToggle.addEventListener("click", function () {
        var open = navList.classList.toggle("is-open");
        navToggle.classList.toggle("is-open", open);
        navToggle.setAttribute("aria-expanded", open ? "true" : "false");
      });
      // 点击导航项后自动收起（移动端）
      $$("a", navList).forEach(function (a) {
        a.addEventListener("click", function () {
          navList.classList.remove("is-open");
          navToggle.classList.remove("is-open");
          navToggle.setAttribute("aria-expanded", "false");
        });
      });
    }

    /* ================= 2. 回到顶部 ================= */
    if (backTop) {
      backTop.addEventListener("click", function () {
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }

    /* ================= 3. 滚动显现动画 ================= */
    var reveals = $$(".reveal");
    if ("IntersectionObserver" in window && reveals.length) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.add("is-visible");
            io.unobserve(en.target);
          }
        });
      }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });
      reveals.forEach(function (el) { io.observe(el); });
    } else {
      reveals.forEach(function (el) { el.classList.add("is-visible"); });
    }

    /* ================= 4. 数字滚动动画 ================= */
    var counters = $$(".stat-num[data-count]");
    function animateCount(el) {
      var target = parseInt(el.getAttribute("data-count"), 10) || 0;
      var small = el.querySelector("small");
      var suffix = small ? small.outerHTML : "";
      var start = null;
      var dur = 1500;
      function step(ts) {
        if (!start) start = ts;
        var p = Math.min((ts - start) / dur, 1);
        var eased = 1 - Math.pow(1 - p, 3); // easeOutCubic
        var val = Math.round(target * eased);
        el.innerHTML = val + suffix;
        if (p < 1) requestAnimationFrame(step);
      }
      requestAnimationFrame(step);
    }
    if (counters.length) {
      if ("IntersectionObserver" in window) {
        var cio = new IntersectionObserver(function (entries) {
          entries.forEach(function (en) {
            if (en.isIntersecting) {
              animateCount(en.target);
              cio.unobserve(en.target);
            }
          });
        }, { threshold: 0.5 });
        counters.forEach(function (el) { cio.observe(el); });
      } else {
        counters.forEach(animateCount);
      }
    }

    /* ================= 5. 节气长廊：复制一份实现无缝滚动 ================= */
    var marqueeTrack = $("#marqueeTrack");
    if (marqueeTrack) {
      marqueeTrack.innerHTML += marqueeTrack.innerHTML;
    }

    /* ================= 6. 节气总览：按季节筛选 ================= */
    var filterBtns = $$(".filter-btn");
    var blocks = $$(".season-block");
    if (filterBtns.length && blocks.length) {
      filterBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
          var f = btn.getAttribute("data-filter");
          filterBtns.forEach(function (b) { b.classList.remove("is-active"); });
          btn.classList.add("is-active");
          blocks.forEach(function (blk) {
            var show = f === "all" || blk.getAttribute("data-block") === f;
            blk.style.display = show ? "" : "none";
            if (show) {
              blk.classList.add("reveal", "is-visible");
            }
          });
        });
      });
    }

    /* ================= 7. 节气知识小测验 ================= */
    var quizForm = $("#quizForm");
    if (quizForm) {
      var ANSWERS = { q1: "B", q2: "A", q3: "B", q4: "A", q5: "B" };
      var quizResult = $("#quizResult");
      var quizScore = $("#quizScore");
      var quizComment = $("#quizComment");
      var quizMsg = $("#quizMsg");

      quizForm.addEventListener("submit", function (e) {
        e.preventDefault();
        var score = 0;
        var answered = 0;
        Object.keys(ANSWERS).forEach(function (key) {
          var picked = quizForm.querySelector('input[name="' + key + '"]:checked');
          if (picked) {
            answered++;
            if (picked.value === ANSWERS[key]) score++;
          }
        });

        if (answered < 5) {
          quizMsg.className = "form-msg bad";
          quizMsg.textContent = "还有题目未作答，请完成全部 5 题。";
          quizResult.classList.remove("show");
          return;
        }

        quizMsg.textContent = "";
        quizScore.innerHTML = score + '<small> / 5</small>';
        var text;
        if (score === 5) text = "满堂彩！你是不折不扣的节气达人，四时流转尽在心中。";
        else if (score >= 4) text = "颇为精通！再补上一点细节，就更臻完善了。";
        else if (score >= 3) text = "初窥门径，已有不错的节气基础，加油！";
        else if (score >= 1) text = "时节如流，值得慢慢品读。不妨回「节气档案」再逛一逛。";
        else text = "没关系，节气之美正待你慢慢发现。";
        quizComment.textContent = text;
        quizResult.classList.add("show");
        quizResult.scrollIntoView({ behavior: "smooth", block: "center" });
      });

      quizForm.addEventListener("reset", function () {
        quizResult.classList.remove("show");
        quizMsg.textContent = "";
      });
    }

    /* ================= 8. 留言板（localStorage 持久化） ================= */
    var msgForm = $("#msgForm");
    var msgList = $("#msgList");
    var msgEmpty = $("#msgEmpty");
    var msgTip = $("#msgTip");
    var STORE_KEY = "sishi_messages_v1";

    function loadMessages() {
      try {
        return JSON.parse(localStorage.getItem(STORE_KEY)) || [];
      } catch (err) {
        return [];
      }
    }
    function saveMessages(list) {
      try {
        localStorage.setItem(STORE_KEY, JSON.stringify(list.slice(0, 30)));
      } catch (err) { /* 隐私模式等环境下静默失败 */ }
    }
    function formatTime(ts) {
      var d = new Date(ts);
      var p = function (n) { return n < 10 ? "0" + n : n; };
      return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate()) + " " + p(d.getHours()) + ":" + p(d.getMinutes());
    }
    function renderMessages() {
      if (!msgList) return;
      var list = loadMessages();
      // 清空（保留空状态提示节点）
      $$(".msg-item", msgList).forEach(function (n) { n.remove(); });
      if (msgEmpty) msgEmpty.style.display = list.length ? "none" : "";
      list.forEach(function (m) {
        var item = document.createElement("article");
        item.className = "msg-item";
        item.innerHTML =
          '<div class="msg-head">' +
            '<span class="msg-name">' + escapeHtml(m.name) + "</span>" +
            '<span class="msg-time">' + escapeHtml(m.time) + "</span>" +
          "</div>" +
          '<p class="msg-body">' + escapeHtml(m.text) + "</p>" +
          '<span class="msg-term">' + escapeHtml(m.term) + " · " + (m.love || 5) + " 分</span>";
        msgList.appendChild(item);
      });
    }
    renderMessages();

    // 滑块数值显示
    var love = $("#mLove");
    var loveVal = $("#loveVal");
    if (love && loveVal) {
      love.addEventListener("input", function () {
        loveVal.textContent = love.value + " 分";
      });
    }

    // 字段校验辅助
    function setInvalid(fieldId, invalid) {
      var f = document.getElementById(fieldId);
      if (f) f.classList.toggle("is-invalid", !!invalid);
      return !invalid;
    }

    if (msgForm) {
      // 输入时即时消除错误
      $$(".input, .textarea", msgForm).forEach(function (el) {
        el.addEventListener("input", function () {
          var field = el.closest(".field");
          if (field) field.classList.remove("is-invalid");
        });
      });
      var agree = $("#mAgree");
      if (agree) {
        agree.addEventListener("change", function () {
          var f = document.getElementById("f-agree");
          if (f) f.classList.remove("is-invalid");
        });
      }

      msgForm.addEventListener("submit", function (e) {
        e.preventDefault();
        var name = $("#mName").value.trim();
        var email = $("#mEmail").value.trim();
        var term = $("#mTerm").value;
        var text = $("#mText").value.trim();
        var isAgree = $("#mAgree").checked;

        var ok = true;
        ok = setInvalid("f-name", !(name.length >= 2 && name.length <= 12)) && ok;
        ok = setInvalid("f-email", !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) && ok;
        ok = setInvalid("f-term", !term) && ok;
        ok = setInvalid("f-text", !(text.length >= 5)) && ok;
        ok = setInvalid("f-agree", !isAgree) && ok;

        if (!ok) {
          msgTip.className = "form-msg bad";
          msgTip.textContent = "请检查标红的必填项后再提交。";
          return;
        }

        var list = loadMessages();
        list.unshift({
          name: name,
          email: email,
          term: term,
          love: love ? parseInt(love.value, 10) : 5,
          text: text,
          time: formatTime(Date.now())
        });
        saveMessages(list);
        renderMessages();

        msgForm.reset();
        if (loveVal) loveVal.textContent = "5 分";
        msgTip.className = "form-msg ok";
        msgTip.textContent = "留言已发布，感谢你与节气相遇！";
        setTimeout(function () { msgTip.textContent = ""; }, 4000);
      });
    }

    /* ================= 9. 演示视频：首次进入可见时提示可静音播放 ================= */
    var demoVideo = $("#demoVideo");
    if (demoVideo) {
      demoVideo.addEventListener("play", function () {
        // 视频自带配乐，播放时降低音量避免突兀
        demoVideo.volume = 0.6;
      });
    }
  });
})();
