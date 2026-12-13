import fh_fablib as fl


fl.require("1.0.20261210")
fl.config.update(
    app="mmmoney",
    domain="mmmoney.406.ch",
    branch="main",
)

ns = fl.Collection(*fl.GENERAL)
