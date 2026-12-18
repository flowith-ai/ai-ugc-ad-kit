// How the page asks for the post link. Change it here; the posted link stays the same.
//   'soft' (default): the film and the Make button are open to everyone; pasting the post link opens the prompts.
//   'hard': the film and the Make button open only after the post link is pasted.
//   'off': everything is open and the paste box is gone. Use it if X labels the post or a Community Note appears.
// allowUrlOverride: ?g=soft or ?g=hard on the link picks the mode for an A/B test ('off' here always wins).
window.HG = { gate: 'soft', allowUrlOverride: true };
