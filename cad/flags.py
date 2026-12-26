"""Deviations from the vendor model and open assumptions (F-xx), logged and shown to the user."""

FLAGS = [
    ("F-01", "Spigot / rim recesses (ST-01, ST-03)",
     "Vendor ZK overlaps SG by 1006.9 mm3 and XG by 142.5 mm3: the vendor covers are solid where the "
     "case rim and the SG spigot sit. Recesses cut line-to-line: ZK top Y -2.20..-1.20 for the SG spigot, "
     "XG top Y -15.10..-14.10 for the ZK rim.",
     "Keep: needed for zero interference; the outside of the servo is unchanged."),
    ("F-02", "Case screw holes made through (ST-01, ST-02)",
     "Vendor ZK/SG show the screw seats but no through holes (solid cosmetic model). Clearance dia 2.2 "
     "through SG and ZK, tapped dia 2.0 (nominal, F-05) in XG down to Y -21.60.",
     "Keep: lets real screws go in and matches how the servo is held together."),
    ("F-03", "Splines replaced by smooth cylinders (ST-04, ST-06)",
     "At your request the vendor 25-tooth spline is not modelled: the horn has a smooth dia 6.00 bore and "
     "the output shaft stub is a smooth dia 6.00 cylinder (= the vendor spline tip dia), line-to-line and "
     "coaxial with the world Y axis. Outside of the horn unchanged. The vendor GE overlapped the horn by "
     "1.84 mm3; the rebuild has 0.",
     "Done. Mate: concentric (bore / shaft) + coincident (horn web underside / shaft top, Y 8.10)."),
    ("F-05", "Tapped holes at nominal diameter",
     "M3 holes (spline stub, idler boss) dia 3.0 and M2 holes (XG case-screw holes) dia 2.0 so the screws fit "
     "line-to-line; vendor draws the idler boss hole dia 2.6. Horn PCD holes (both discs) now dia 3.0 too, so the supplied M3x6 disc screws fit line-to-line (vendor 2.5 tap drill); cover "
     "mounting holes stay dia 1.6 as drawn (Waveshare: M2 self-tapping).",
     "Keep. Threads are cosmetic: add Cosmetic Threads in SolidWorks if wanted."),
    ("F-06", "Sealed internal voids filled",
     "The vendor SG has 3 and XG 7 small sealed internal voids (modelling leftovers). Filled.",
     "Keep: sealed voids break FeatureWorks and mean nothing physically."),
    ("F-07", "Idler screw simplified (ST-12)",
     "M3x4 flange pan head from the remodel: dia 7.5 x 0.7 washer face, plain cross recess.",
     "Keep."),
    ("F-08", "Connector housings and pins (ST-07, ST-08)",
     "Shape from the remodel (STS3215_c.step), moved 1.0 toward the cable side so the mouth is flush with "
     "the vendor bay ceiling Y -22.60; one pocket in XG for both. Pins cut flush with the housing top "
     "(the remodel runs them 8.7 mm on into the case body, which is solid). Pin holes dia 0.70 "
     "(remodel 0.67) to fit the dia 0.70 pins. No PCB is modelled.",
     "Keep for a mount/cable-routing model. If you later model the PCB, extend the pins."),
    ("F-09", "Case screws M2x25 pan head, head dia 3.5 (ST-13)",
     "No source gives these. The remodel uses M2x4/M2x6 that only reach the middle case and dia 4.0 heads "
     "that do not fit the vendor dia 3.5 seats / R1.9 pockets. Chosen: JIS M2 pan dk 3.5 k 1.3, length 25 "
     "(tips Y -20.1 / -20.2, 6 mm in the bottom cover).",
     "Check one screw of a real servo if you have one; change L in st13 if it differs."),
    ("F-10", "Logo / text not modelled",
     "Vendor and remodel carry embossed text (remodel: 135 extruded-text faces). Left out; the label recess "
     "on the top cover (0.15 deep) and the window recess on the bottom cover are modelled.",
     "Keep: text is the usual cause of 'Imported' leftovers in FeatureWorks."),
    ("F-11", "B-spline fillet patches on the covers (ST-02, ST-03)",
     "The R0.25 outer-edge rounds follow the drafted R2 corners; along those elliptical edges the round can "
     "only be a B-spline (6 faces on ST-02, 8 on ST-03, 0.03-0.6 mm2 each; the vendor model has the same). "
     "Everything else is plane / cylinder / cone / torus / sphere.",
     "Try FeatureWorks as is: it normally recognises these as constant-radius fillets. If it leaves them "
     "unrecognised, I can drop the outer R0.25 rounds on the covers: with them off both covers are fully analytic."),
    ("F-12", "Mounting holes deepened to 4.5 mm (ST-02, ST-03)",
     "Vendor model draws the 8 M2 mounting holes 1.6 (front) / 3.0 (back) deep - cosmetic. Waveshare supplies "
     "2x6 self-tapping screws for them, a community holder (1.5 mm plates) puts them 4.5 deep, Feetech's 2.0 "
     "brackets 4.0 deep. Modelled 4.5 deep, dia 1.6.",
     "Measure one hole on a real servo (thin drill bit or wire, mark, measure) and send me the depth."),
]
