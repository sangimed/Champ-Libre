"use strict";

{
  const saveButton = byId("save-profile-button");
  const deleteButton = byId("delete-profile-button");
  const profileMessage = byId("profile-message");

  function showProfileMessage(message = "") {
    profileMessage.hidden = !message;
    profileMessage.textContent = message;
  }

  window.renderStudioProfiles = locked => {
    const saved = Object.hasOwn(state.profiles || {}, fields.address.value);
    saveButton.disabled = locked;
    deleteButton.disabled = locked;
    deleteButton.hidden = !saved;
  };

  form.addEventListener("input", () => showProfileMessage());
  saveButton.addEventListener("click", () => {
    const address = fields.address.value;
    showProfileMessage();
    void command("/api/save-profile", {
      address,
      interface: state.profiles?.[address]?.interface || "",
      mode: fields.mode.value,
      network: fields.network.value,
      ssid: fields.ssid.value,
      camera_ip: fields.camera_ip.value.trim(),
      rtmp_address: fields.rtmp_address.value.trim(),
      resolution: fields.resolution.value,
      bitrate: Number(fields.bitrate.value),
      virtual_camera: fields.virtual_camera.checked,
      remember_password: fields.remember_password.checked,
    }, () => {
      showProfileMessage(fields.password.value
        ? "Settings saved. Start a stream to use the entered Wi-Fi password."
        : "Settings saved.");
    });
  });
  deleteButton.addEventListener("click", () => {
    const address = fields.address.value;
    const saved = state.profiles?.[address];
    if (!saved) return;
    const prompt = saved.password_saved
      ? "Delete this camera’s saved settings? Its Wi-Fi password stays in the system vault."
      : "Delete this camera’s saved settings?";
    if (!window.confirm(prompt)) return;
    showProfileMessage();
    let deleted = false;
    void command("/api/delete-profile", { address }, () => {
      deleted = true;
      if (fields.address.value === address) loadProfile({ address });
      showProfileMessage("Profile deleted.");
    }).then(() => {
      if (deleted && document.activeElement === byId("status-message")) {
        saveButton.focus({ preventScroll: true });
      }
    });
  });
}
