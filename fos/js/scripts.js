/*!
 * Start Bootstrap - Creative v6.0.3 (https://startbootstrap.com/themes/creative)
 * Copyright 2013-2020 Start Bootstrap
 * Licensed under MIT (https://github.com/StartBootstrap/startbootstrap-creative/blob/master/LICENSE)
 */
(function($) {
  "use strict"; // Start of use strict

  // Smooth scrolling using jQuery easing
  $('a.js-scroll-trigger[href*="#"]:not([href="#"])').click(function() {
    if (location.pathname.replace(/^\//, '') == this.pathname.replace(/^\//, '') && location.hostname == this.hostname) {
      var target = $(this.hash);
      target = target.length ? target : $('[name=' + this.hash.slice(1) + ']');
      if (target.length) {
        $('html, body').animate({
          scrollTop: (target.offset().top - 72)
        }, 1000, "easeInOutExpo");
        return false;
      }
    }
  });

  // Closes responsive menu when a scroll trigger link is clicked
  $('.js-scroll-trigger').click(function() {
    $('.navbar-collapse').collapse('hide');
  });

  // NEW NAVBAR SCROLL BEHAVIOR - FIXED VERSION
  var navbarCollapse = function() {
    var masthead = $('header.masthead');
    var navbar = $('#mainNav');
    var scrollTop = $(window).scrollTop();
    
    if (masthead.length) {
      var mastheadBottom = masthead.offset().top + masthead.outerHeight();
      
      if (scrollTop > mastheadBottom - 100) {
        // Scrolled past masthead - add colored background
        navbar.addClass("navbar-scrolled");
        navbar.addClass("scrolled");
      } else {
        // Still in masthead area - transparent background
        navbar.removeClass("navbar-scrolled");
        navbar.removeClass("scrolled");
      }
    } else {
      // Fallback if no masthead found
      if (scrollTop > 100) {
        navbar.addClass("navbar-scrolled");
        navbar.addClass("scrolled");
      } else {
        navbar.removeClass("navbar-scrolled");
        navbar.removeClass("scrolled");
      }
    }
  };

  // Initialize navbar position and behavior
  var initializeNavbar = function() {
    var navbar = $('#mainNav');
    
    // Ensure navbar is fixed at top
    navbar.css({
      'position': 'fixed',
      'top': '0',
      'width': '100%',
      'z-index': '1000',
      'background': 'transparent'
    });
    
    // Apply initial state
    navbarCollapse();
  };

  // Initialize on document ready
  $(document).ready(function() {
    initializeNavbar();
    
    // Collapse the navbar when page is scrolled
    $(window).scroll(navbarCollapse);
    
    // Remove the old scrollspy if it's causing issues
    $('body').scrollspy({
      target: '#mainNav',
      offset: 75
    });
  });

})(jQuery); // End of use strict