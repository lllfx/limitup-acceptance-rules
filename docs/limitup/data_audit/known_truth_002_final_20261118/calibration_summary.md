# calibration_summary

```text
{
 "R1": {
  "meta": {
   "root": "R1",
   "sigma0": 0.000282174117666461,
   "delta": 0.0005,
   "threshold_F": 0.001064348235332922,
   "rows": 88477,
   "base_rate": 0.2458379013754987
  },
  "groups": {
   "seed_null": {
    "n": 40,
    "true_gain_estimate": 0.00013423657363263798,
    "true_gain_se": 2.7787790522602104e-05,
    "sd_of_measured_gain": 0.00017574541839012652,
    "mean_hac_se": 0.00023180885017779103,
    "search_gain_mean": 4.97029150528665e-05,
    "accepted": {
     "F": 0,
     "naive": 32,
     "ttest": 2,
     "sign": 9,
     "hac": 1,
     "hac_bonf48": 0
    },
    "rate": {
     "F": 0.0,
     "naive": 0.8,
     "ttest": 0.05,
     "sign": 0.225,
     "hac": 0.025,
     "hac_bonf48": 0.0
    },
    "rate_ci95": {
     "F": [
      -6.938893903907228e-18,
      0.08762453925039232
     ],
     "naive": [
      0.6524239261814333,
      0.8950013502683314
     ],
     "ttest": [
      0.013820377146101098,
      0.165041708179252
     ],
     "sign": [
      0.1231595325467853,
      0.3750339640409305
     ],
     "hac": [
      0.0044267174077949195,
      0.1288165948800778
     ],
     "hac_bonf48": [
      -6.938893903907228e-18,
      0.08762453925039232
     ]
    }
   },
   "noise_null": {
    "n": 200,
    "true_gain_estimate": -6.136909312301752e-05,
    "true_gain_se": 7.0593217553074125e-06,
    "sd_of_measured_gain": 9.983388567511187e-05,
    "mean_hac_se": 0.00013551624479229854,
    "search_gain_mean": 3.809903102005373e-05,
    "accepted": {
     "F": 0,
     "naive": 58,
     "ttest": 0,
     "sign": 13,
     "hac": 0,
     "hac_bonf48": 0
    },
    "rate": {
     "F": 0.0,
     "naive": 0.29,
     "ttest": 0.0,
     "sign": 0.065,
     "hac": 0.0,
     "hac_bonf48": 0.0
    },
    "rate_ci95": {
     "F": [
      0.0,
      0.018846005918320894
     ],
     "naive": [
      0.2315392689125782,
      0.3563760535731166
     ],
     "ttest": [
      0.0,
      0.018846005918320894
     ],
     "sign": [
      0.03837598764975976,
      0.10802003749917945
     ],
     "hac": [
      0.0,
      0.018846005918320894
     ],
     "hac_bonf48": [
      0.0,
      0.018846005918320894
     ]
    }
   },
   "planted_05": {
    "n": 30,
    "true_gain_estimate": -3.866219235390085e-05,
    "true_gain_se": 2.5783875979742384e-05,
    "sd_of_measured_gain": 0.0001412241049402052,
    "mean_hac_se": 0.00016432343908265862,
    "search_gain_mean": 9.865342068536943e-05,
    "accepted": {
     "F": 0,
     "naive": 12,
     "ttest": 0,
     "sign": 8,
     "hac": 0,
     "hac_bonf48": 0
    },
    "rate": {
     "F": 0.0,
     "naive": 0.4,
     "ttest": 0.0,
     "sign": 0.26666666666666666,
     "hac": 0.0,
     "hac_bonf48": 0.0
    },
    "rate_ci95": {
     "F": [
      -1.3877787807814457e-17,
      0.113517091390478
     ],
     "naive": [
      0.24590394326083403,
      0.5767994750172616
     ],
     "ttest": [
      -1.3877787807814457e-17,
      0.113517091390478
     ],
     "sign": [
      0.14182495553910618,
      0.4444830204431169
     ],
     "hac": [
      -1.3877787807814457e-17,
      0.113517091390478
     ],
     "hac_bonf48": [
      -1.3877787807814457e-17,
      0.113517091390478
     ]
    }
   },
   "planted_10": {
    "n": 30,
    "true_gain_estimate": 0.0004368145980366067,
    "true_gain_se": 3.4822893175889165e-05,
    "sd_of_measured_gain": 0.0001907328411002721,
    "mean_hac_se": 0.00025167321761401177,
    "search_gain_mean": 0.0003921726784357433,
    "accepted": {
     "F": 0,
     "naive": 30,
     "ttest": 16,
     "sign": 18,
     "hac": 16,
     "hac_bonf48": 2
    },
    "rate": {
     "F": 0.0,
     "naive": 1.0,
     "ttest": 0.5333333333333333,
     "sign": 0.6,
     "hac": 0.5333333333333333,
     "hac_bonf48": 0.06666666666666667
    },
    "rate_ci95": {
     "F": [
      -1.3877787807814457e-17,
      0.113517091390478
     ],
     "naive": [
      0.8864829086095221,
      1.0
     ],
     "ttest": [
      0.3614201328152505,
      0.6976787277587178
     ],
     "sign": [
      0.42320052498273836,
      0.7540960567391659
     ],
     "hac": [
      0.3614201328152505,
      0.6976787277587178
     ],
     "hac_bonf48": [
      0.01847663532769335,
      0.21323817721072091
     ]
    }
   },
   "planted_15": {
    "n": 30,
    "true_gain_estimate": 0.0013171175757128585,
    "true_gain_se": 4.690757101119159e-05,
    "sd_of_measured_gain": 0.0002569233476060505,
    "mean_hac_se": 0.00034806990718644186,
    "search_gain_mean": 0.0010212670289551258,
    "accepted": {
     "F": 4,
     "naive": 30,
     "ttest": 30,
     "sign": 25,
     "hac": 30,
     "hac_bonf48": 26
    },
    "rate": {
     "F": 0.13333333333333333,
     "naive": 1.0,
     "ttest": 1.0,
     "sign": 0.8333333333333334,
     "hac": 1.0,
     "hac_bonf48": 0.8666666666666667
    },
    "rate_ci95": {
     "F": [
      0.05309569424218104,
      0.2968168394441695
     ],
     "naive": [
      0.8864829086095221,
      1.0
     ],
     "ttest": [
      0.8864829086095221,
      1.0
     ],
     "sign": [
      0.6643529481431982,
      0.9266356575964831
     ],
     "hac": [
      0.8864829086095221,
      1.0
     ],
     "hac_bonf48": [
      0.7031831605558306,
      0.9469043057578189
     ]
    }
   },
   "planted_20": {
    "n": 30,
    "true_gain_estimate": 0.0027845205897639386,
    "true_gain_se": 7.545323357265159e-05,
    "sd_of_measured_gain": 0.0004132743806444739,
    "mean_hac_se": 0.0005151522534534083,
    "search_gain_mean": 0.0020598746746292853,
    "accepted": {
     "F": 30,
     "naive": 30,
     "ttest": 30,
     "sign": 30,
     "hac": 30,
     "hac_bonf48": 30
    },
    "rate": {
     "F": 1.0,
     "naive": 1.0,
     "ttest": 1.0,
     "sign": 1.0,
     "hac": 1.0,
     "hac_bonf48": 1.0
    },
    "rate_ci95": {
     "F": [
      0.8864829086095221,
      1.0
     ],
     "naive": [
      0.8864829086095221,
      1.0
     ],
     "ttest": [
      0.8864829086095221,
      1.0
     ],
     "sign": [
      0.8864829086095221,
      1.0
     ],
     "hac": [
      0.8864829086095221,
      1.0
     ],
     "hac_bonf48": [
      0.8864829086095221,
      1.0
     ]
    }
   },
   "planted_30": {
    "n": 30,
    "true_gain_estimate": 0.006192870102579049,
    "true_gain_se": 9.583306786618023e-05,
    "sd_of_measured_gain": 0.0005248993302523039,
    "mean_hac_se": 0.0008900120954800698,
    "search_gain_mean": 0.0052822692058202845,
    "accepted": {
     "F": 30,
     "naive": 30,
     "ttest": 30,
     "sign": 30,
     "hac": 30,
     "hac_bonf48": 30
    },
    "rate": {
     "F": 1.0,
     "naive": 1.0,
     "ttest": 1.0,
     "sign": 1.0,
     "hac": 1.0,
     "hac_bonf48": 1.0
    },
    "rate_ci95": {
     "F": [
      0.8864829086095221,
      1.0
     ],
     "naive": [
      0.8864829086095221,
      1.0
     ],
     "ttest": [
      0.8864829086095221,
      1.0
     ],
     "sign": [
      0.8864829086095221,
      1.0
     ],
     "hac": [
      0.8864829086095221,
      1.0
     ],
     "hac_bonf48": [
      0.8864829086095221,
      1.0
     ]
    }
   }
  },
  "threshold_curve": {
   "0.0000": {
    "seed_null": 0.025,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.5333333333333333,
    "planted_15": 1.0,
    "planted_20": 1.0,
    "planted_30": 1.0
   },
   "0.0005": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.8666666666666667,
    "planted_20": 1.0,
    "planted_30": 1.0
   },
   "0.0010": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.2,
    "planted_20": 1.0,
    "planted_30": 1.0
   },
   "0.0015": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.0,
    "planted_20": 0.8666666666666667,
    "planted_30": 1.0
   },
   "0.0020": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.0,
    "planted_20": 0.4666666666666667,
    "planted_30": 1.0
   },
   "0.0030": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.0,
    "planted_20": 0.0,
    "planted_30": 1.0
   },
   "0.0040": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.0,
    "planted_20": 0.0,
    "planted_30": 0.9
   }
  },
  "selection": {
   "all_null": {
    "rounds": 2000,
    "picked_the_planted_edit": 0.0,
    "accepted_rate": {
     "F": 0.0,
     "naive": 0.222,
     "ttest": 0.0,
     "sign": 0.054,
     "hac": 0.0,
     "hac_bonf48": 0.0
    }
   },
   "one_planted_05": {
    "rounds": 2000,
    "picked_the_planted_edit": 0.315,
    "accepted_rate": {
     "F": 0.0,
     "naive": 0.2135,
     "ttest": 0.0,
     "sign": 0.1685,
     "hac": 0.0,
     "hac_bonf48": 0.0
    }
   },
   "one_planted_10": {
    "rounds": 2000,
    "picked_the_planted_edit": 0.7755,
    "accepted_rate": {
     "F": 0.0,
     "naive": 0.8305,
     "ttest": 0.4215,
     "sign": 0.4395,
     "hac": 0.4235,
     "hac_bonf48": 0.06
    }
   },
   "one_planted_15": {
    "rounds": 2000,
    "picked_the_planted_edit": 0.8805,
    "accepted_rate": {
     "F": 0.091,
     "naive": 0.9075,
     "ttest": 0.8805,
     "sign": 0.7145,
     "hac": 0.8805,
     "hac_bonf48": 0.739
    }
   },
   "one_planted_20": {
    "rounds": 2000,
    "picked_the_planted_edit": 0.987,
    "accepted_rate": {
     "F": 0.987,
     "naive": 0.99,
     "ttest": 0.987,
     "sign": 0.989,
     "hac": 0.987,
     "hac_bonf48": 0.987
    }
   },
   "one_planted_30": {
    "rounds": 2000,
    "picked_the_planted_edit": 1.0,
    "accepted_rate": {
     "F": 1.0,
     "naive": 1.0,
     "ttest": 1.0,
     "sign": 1.0,
     "hac": 1.0,
     "hac_bonf48": 1.0
    }
   }
  }
 },
 "R2": {
  "meta": {
   "root": "R2",
   "sigma0": 0.000776220679044542,
   "delta": 0.0005,
   "threshold_F": 0.002052441358089084,
   "rows": 88477,
   "base_rate": 0.2458379013754987
  },
  "groups": {
   "seed_null": {
    "n": 40,
    "true_gain_estimate": 0.0007324893083317123,
    "true_gain_se": 3.6941845852800316e-05,
    "sd_of_measured_gain": 0.00023364074773138868,
    "mean_hac_se": 0.0005981653136157728,
    "search_gain_mean": -2.5645185940354804e-05,
    "accepted": {
     "F": 0,
     "naive": 40,
     "ttest": 6,
     "sign": 4,
     "hac": 6,
     "hac_bonf48": 0
    },
    "rate": {
     "F": 0.0,
     "naive": 1.0,
     "ttest": 0.15,
     "sign": 0.1,
     "hac": 0.15,
     "hac_bonf48": 0.0
    },
    "rate_ci95": {
     "F": [
      -6.938893903907228e-18,
      0.08762453925039232
     ],
     "naive": [
      0.9123754607496077,
      1.0
     ],
     "ttest": [
      0.07061091708507435,
      0.2907262603902003
     ],
     "sign": [
      0.03957888759557486,
      0.23052074380473897
     ],
     "hac": [
      0.07061091708507435,
      0.2907262603902003
     ],
     "hac_bonf48": [
      -6.938893903907228e-18,
      0.08762453925039232
     ]
    }
   },
   "noise_null": {
    "n": 200,
    "true_gain_estimate": 0.00013371768420235313,
    "true_gain_se": 1.2771211566191422e-05,
    "sd_of_measured_gain": 0.00018061220604844046,
    "mean_hac_se": 0.0002806031681929288,
    "search_gain_mean": 7.37225411926965e-05,
    "accepted": {
     "F": 0,
     "naive": 149,
     "ttest": 0,
     "sign": 0,
     "hac": 0,
     "hac_bonf48": 0
    },
    "rate": {
     "F": 0.0,
     "naive": 0.745,
     "ttest": 0.0,
     "sign": 0.0,
     "hac": 0.0,
     "hac_bonf48": 0.0
    },
    "rate_ci95": {
     "F": [
      0.0,
      0.018846005918320894
     ],
     "naive": [
      0.6803694869280502,
      0.8003959701719726
     ],
     "ttest": [
      0.0,
      0.018846005918320894
     ],
     "sign": [
      0.0,
      0.018846005918320894
     ],
     "hac": [
      0.0,
      0.018846005918320894
     ],
     "hac_bonf48": [
      0.0,
      0.018846005918320894
     ]
    }
   },
   "planted_05": {
    "n": 30,
    "true_gain_estimate": 0.00018682142857427383,
    "true_gain_se": 3.535666881767145e-05,
    "sd_of_measured_gain": 0.00019365645069678163,
    "mean_hac_se": 0.00030049385310065434,
    "search_gain_mean": 0.00024090810631880575,
    "accepted": {
     "F": 0,
     "naive": 25,
     "ttest": 0,
     "sign": 1,
     "hac": 0,
     "hac_bonf48": 0
    },
    "rate": {
     "F": 0.0,
     "naive": 0.8333333333333334,
     "ttest": 0.0,
     "sign": 0.03333333333333333,
     "hac": 0.0,
     "hac_bonf48": 0.0
    },
    "rate_ci95": {
     "F": [
      -1.3877787807814457e-17,
      0.113517091390478
     ],
     "naive": [
      0.6643529481431982,
      0.9266356575964831
     ],
     "ttest": [
      -1.3877787807814457e-17,
      0.113517091390478
     ],
     "sign": [
      0.0059084379948573795,
      0.16670751396958874
     ],
     "hac": [
      -1.3877787807814457e-17,
      0.113517091390478
     ],
     "hac_bonf48": [
      -1.3877787807814457e-17,
      0.113517091390478
     ]
    }
   },
   "planted_10": {
    "n": 30,
    "true_gain_estimate": 0.0007334952064844766,
    "true_gain_se": 5.179777998397832e-05,
    "sd_of_measured_gain": 0.00028370812525914504,
    "mean_hac_se": 0.0003849901037071862,
    "search_gain_mean": 0.0006108088816295983,
    "accepted": {
     "F": 0,
     "naive": 30,
     "ttest": 7,
     "sign": 10,
     "hac": 20,
     "hac_bonf48": 1
    },
    "rate": {
     "F": 0.0,
     "naive": 1.0,
     "ttest": 0.23333333333333334,
     "sign": 0.3333333333333333,
     "hac": 0.6666666666666666,
     "hac_bonf48": 0.03333333333333333
    },
    "rate_ci95": {
     "F": [
      -1.3877787807814457e-17,
      0.113517091390478
     ],
     "naive": [
      0.8864829086095221,
      1.0
     ],
     "ttest": [
      0.11792239210501232,
      0.40928672330324267
     ],
     "sign": [
      0.19230295526846194,
      0.5122027418616973
     ],
     "hac": [
      0.48779725813830266,
      0.807697044731538
     ],
     "hac_bonf48": [
      0.0059084379948573795,
      0.16670751396958874
     ]
    }
   },
   "planted_15": {
    "n": 30,
    "true_gain_estimate": 0.001533559468821617,
    "true_gain_se": 4.686371951985768e-05,
    "sd_of_measured_gain": 0.0002566831630962122,
    "mean_hac_se": 0.0004640918150856878,
    "search_gain_mean": 0.0011386563601846968,
    "accepted": {
     "F": 0,
     "naive": 30,
     "ttest": 29,
     "sign": 24,
     "hac": 30,
     "hac_bonf48": 19
    },
    "rate": {
     "F": 0.0,
     "naive": 1.0,
     "ttest": 0.9666666666666667,
     "sign": 0.8,
     "hac": 1.0,
     "hac_bonf48": 0.6333333333333333
    },
    "rate_ci95": {
     "F": [
      -1.3877787807814457e-17,
      0.113517091390478
     ],
     "naive": [
      0.8864829086095221,
      1.0
     ],
     "ttest": [
      0.8332924860304112,
      0.9940915620051425
     ],
     "sign": [
      0.6269395261897256,
      0.9049502189759876
     ],
     "hac": [
      0.8864829086095221,
      1.0
     ],
     "hac_bonf48": [
      0.45513246433604937,
      0.7812629779598231
     ]
    }
   },
   "planted_20": {
    "n": 30,
    "true_gain_estimate": 0.0031080340843890096,
    "true_gain_se": 5.9564675742531376e-05,
    "sd_of_measured_gain": 0.00032624916534665214,
    "mean_hac_se": 0.0007052912829601534,
    "search_gain_mean": 0.0022611660254017864,
    "accepted": {
     "F": 13,
     "naive": 30,
     "ttest": 30,
     "sign": 30,
     "hac": 30,
     "hac_bonf48": 29
    },
    "rate": {
     "F": 0.43333333333333335,
     "naive": 1.0,
     "ttest": 1.0,
     "sign": 1.0,
     "hac": 1.0,
     "hac_bonf48": 0.9666666666666667
    },
    "rate_ci95": {
     "F": [
      0.2737723743061511,
      0.6080299045459127
     ],
     "naive": [
      0.8864829086095221,
      1.0
     ],
     "ttest": [
      0.8864829086095221,
      1.0
     ],
     "sign": [
      0.8864829086095221,
      1.0
     ],
     "hac": [
      0.8864829086095221,
      1.0
     ],
     "hac_bonf48": [
      0.8332924860304112,
      0.9940915620051425
     ]
    }
   },
   "planted_30": {
    "n": 30,
    "true_gain_estimate": 0.006458940489323243,
    "true_gain_se": 9.727340655075963e-05,
    "sd_of_measured_gain": 0.0005327883901322184,
    "mean_hac_se": 0.0010987005794427915,
    "search_gain_mean": 0.005503065169043137,
    "accepted": {
     "F": 30,
     "naive": 30,
     "ttest": 30,
     "sign": 30,
     "hac": 30,
     "hac_bonf48": 30
    },
    "rate": {
     "F": 1.0,
     "naive": 1.0,
     "ttest": 1.0,
     "sign": 1.0,
     "hac": 1.0,
     "hac_bonf48": 1.0
    },
    "rate_ci95": {
     "F": [
      0.8864829086095221,
      1.0
     ],
     "naive": [
      0.8864829086095221,
      1.0
     ],
     "ttest": [
      0.8864829086095221,
      1.0
     ],
     "sign": [
      0.8864829086095221,
      1.0
     ],
     "hac": [
      0.8864829086095221,
      1.0
     ],
     "hac_bonf48": [
      0.8864829086095221,
      1.0
     ]
    }
   }
  },
  "threshold_curve": {
   "0.0000": {
    "seed_null": 0.15,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.6666666666666666,
    "planted_15": 1.0,
    "planted_20": 1.0,
    "planted_30": 1.0
   },
   "0.0005": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.03333333333333333,
    "planted_15": 0.8666666666666667,
    "planted_20": 1.0,
    "planted_30": 1.0
   },
   "0.0010": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.23333333333333334,
    "planted_20": 1.0,
    "planted_30": 1.0
   },
   "0.0015": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.0,
    "planted_20": 0.9333333333333333,
    "planted_30": 1.0
   },
   "0.0020": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.0,
    "planted_20": 0.5333333333333333,
    "planted_30": 1.0
   },
   "0.0030": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.0,
    "planted_20": 0.0,
    "planted_30": 1.0
   },
   "0.0040": {
    "seed_null": 0.0,
    "noise_null": 0.0,
    "planted_05": 0.0,
    "planted_10": 0.0,
    "planted_15": 0.0,
    "planted_20": 0.0,
    "planted_30": 0.9
   }
  },
  "selection": {
   "all_null": {
    "rounds": 2000,
    "picked_the_planted_edit": 0.0,
    "accepted_rate": {
     "F": 0.0,
     "naive": 0.6705,
     "ttest": 0.0,
     "sign": 0.0,
     "hac": 0.0,
     "hac_bonf48": 0.0
    }
   },
   "one_planted_05": {
    "rounds": 2000,
    "picked_the_planted_edit": 0.5015,
    "accepted_rate": {
     "F": 0.0,
     "naive": 0.7625,
     "ttest": 0.0,
     "sign": 0.0375,
     "hac": 0.0,
     "hac_bonf48": 0.0
    }
   },
   "one_planted_10": {
    "rounds": 2000,
    "picked_the_planted_edit": 0.8355,
    "accepted_rate": {
     "F": 0.0,
     "naive": 0.9485,
     "ttest": 0.235,
     "sign": 0.269,
     "hac": 0.5945,
     "hac_bonf48": 0.029
    }
   },
   "one_planted_15": {
    "rounds": 2000,
    "picked_the_planted_edit": 0.9715,
    "accepted_rate": {
     "F": 0.0,
     "naive": 0.989,
     "ttest": 0.939,
     "sign": 0.775,
     "hac": 0.9715,
     "hac_bonf48": 0.601
    }
   },
   "one_planted_20": {
    "rounds": 2000,
    "picked_the_planted_edit": 1.0,
    "accepted_rate": {
     "F": 0.426,
     "naive": 1.0,
     "ttest": 1.0,
     "sign": 1.0,
     "hac": 1.0,
     "hac_bonf48": 0.9725
    }
   },
   "one_planted_30": {
    "rounds": 2000,
    "picked_the_planted_edit": 1.0,
    "accepted_rate": {
     "F": 1.0,
     "naive": 1.0,
     "ttest": 1.0,
     "sign": 1.0,
     "hac": 1.0,
     "hac_bonf48": 1.0
    }
   }
  }
 }
}

R1  sigma0 0.00028  rule-F threshold 0.00106
group           n true gain           F       naive       ttest        sign         hac  hac_bonf48
seed_null      40 +0.00013        0.0%       80.0%        5.0%       22.5%        2.5%        0.0%
noise_null    200 -0.00006        0.0%       29.0%        0.0%        6.5%        0.0%        0.0%
planted_05     30 -0.00004        0.0%       40.0%        0.0%       26.7%        0.0%        0.0%
planted_10     30 +0.00044        0.0%      100.0%       53.3%       60.0%       53.3%        6.7%
planted_15     30 +0.00132       13.3%      100.0%      100.0%       83.3%      100.0%       86.7%
planted_20     30 +0.00278      100.0%      100.0%      100.0%      100.0%      100.0%      100.0%
planted_30     30 +0.00619      100.0%      100.0%      100.0%      100.0%      100.0%      100.0%

R2  sigma0 0.00078  rule-F threshold 0.00205
group           n true gain           F       naive       ttest        sign         hac  hac_bonf48
seed_null      40 +0.00073        0.0%      100.0%       15.0%       10.0%       15.0%        0.0%
noise_null    200 +0.00013        0.0%       74.5%        0.0%        0.0%        0.0%        0.0%
planted_05     30 +0.00019        0.0%       83.3%        0.0%        3.3%        0.0%        0.0%
planted_10     30 +0.00073        0.0%      100.0%       23.3%       33.3%       66.7%        3.3%
planted_15     30 +0.00153        0.0%      100.0%       96.7%       80.0%      100.0%       63.3%
planted_20     30 +0.00311       43.3%      100.0%      100.0%      100.0%      100.0%       96.7%
planted_30     30 +0.00646      100.0%      100.0%      100.0%      100.0%      100.0%      100.0%

```

Exit code: 0
