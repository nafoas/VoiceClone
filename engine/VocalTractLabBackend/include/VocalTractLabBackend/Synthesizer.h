// ****************************************************************************
// This file is part of VocalTractLab.
// Copyright (C) 2020, Peter Birkholz, Dresden, Germany
// www.vocaltractlab.de
// author: Peter Birkholz
//
// This program is free software: you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation, either version 3 of the License, or
// (at your option) any later version.
//
// This program is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with this program. If not, see <http://www.gnu.org/licenses/>.
//
// ****************************************************************************

#ifndef __SYNTHESIZER_H__
#define __SYNTHESIZER_H__

#include "TdsModel.h"
#include "Tube.h"
#include "Glottis.h"
#include "VocalTract.h"
#include "GesturalScore.h"
#include "Dsp.h"
#include "IirFilter.h"
#include <vector>

using namespace std;

// ****************************************************************************
/// With this class, the user can incrementally synthesize a speech signal on 
/// the basis of a sequence of states of the vocal fold model and the vocal 
/// tract model or the tube shape.
/// In the time intervals between the provided states, the tube shapes are
/// linearly interpolated for the synthesis.
// ****************************************************************************

class Synthesizer
{
  // **************************************************************************
  // Public data.
  // **************************************************************************

public:
  // This is the default step size for the incremental synthesis 
  // corresponding to about 2.5 ms at our sampling rate of 44100 Hz.
  static const int NUM_CHUNCK_SAMPLES = 110;

  // **************************************************************************
  // Public functions.
  // **************************************************************************

public:
  Synthesizer();
  ~Synthesizer();

  void init(Glottis *glottis, VocalTract *vocalTract, TdsModel *tdsModel);
  void reset();
  void add(double *newGlottisParams, double *newTractParams, int numSamples, vector<double> &audio);
  void add(double *newGlottisParams, Tube *newTube, int numSamples, vector<double> &audio);
  // [bun] The tube driven by a given airflow at the top of the folds (his own buzz), one value per sample
  // (cm^3/s); the engine's vocal folds are not used (held shut, no aspiration).
  void addFlow(Tube *newTube, const double *flow_cm3_s, int numSamples, vector<double> &audio);
  // [bun] The tube driven by lungs pushing air through folds whose OPENING is given (his buzz opening his folds):
  // area_cm2 per sample (both glottis sections), the lungs at lungPressure_dPa, folds glottisThickness_cm deep. The
  // airflow comes from the physics (pressure across the folds, the air's mass, the tube's load); glottalFlowOut
  // (optional, per sample) receives the flow leaving the folds. No aspiration noise.
  // followPressure: the opening shrinks with the push across the folds, as VocalTractLab's geometric folds'
  // swing does: area x sqrt(max(0, lung - supraglottal (25 Hz low-pass)) / lung).
  void addArea(Tube *newTube, const double *area_cm2, double lungPressure_dPa, double glottisThickness_cm,
               int numSamples, vector<double> &audio, double *glottalFlowOut, bool followPressure = false);
  // [bun] The output's band limit (Hz; VocalTractLab's own: SYNTHETIC_SPEECH_BANDWIDTH_HZ = 12000).
  void setOutputBandwidth(double bandwidth_hz);
  // [bun] (diagnostics) how much of each exit is heard in addFlow(): mouth, nostrils, walls (default 1, 1, 1).
  double pathWeight[3] = { 1.0, 1.0, 1.0 };

  // **************************************************************************

  static void copySignal(vector<double> &sourceSignal, Signal16 &targetSignal, 
    int startPosInTarget);

  static void synthesizeGesturalScore(GesturalScore *gesturalScore, 
    TdsModel *tdsModel, vector<double> &audio, bool enableConsoleOutput = true);

  static bool synthesizeTubeSequence(string fileName,
    Glottis *glottis, TdsModel *tdsModel, vector<double> &audio);

  static bool synthesizeTractSequence(string fileName,
    Glottis *glottis, VocalTract *vocalTract, TdsModel *tdsModel, vector<double> &audio);

  static void synthesizeStaticPhoneme(Glottis *glottis, VocalTract *vocalTract,
    TdsModel *tdsModel, bool shortLength, bool useConstantF0, vector<double> &audio);

  static bool gesturalScoreToTractSequenceFile(GesturalScore *gesturalScore, string fileName);
  static bool gesturalScoreToTubeSequenceFile(GesturalScore *gesturalScore, string fileName);


  // **************************************************************************
  // Private data.
  // **************************************************************************

private:
  // The three models are *not* owned by this class, but just used.
  Glottis *glottis;
  VocalTract *vocalTract;
  TdsModel *tdsModel;

  Tube prevTube;
  Tube tube;
  double prevGlottisParams[Glottis::MAX_CONTROL_PARAMS];

  static const int TDS_BUFFER_LENGTH = 256;
  static const int TDS_BUFFER_MASK = 255;

  double *outputFlow;
  double *outputPressure;
  IirFilter outputPressureFilter;
  // [bun] addArea(): the pressure above the folds, low-passed at 25 Hz (as GeometricGlottis does), for followPressure
  IirFilter areaSupraPressureFilter;
  bool initialShapesSet;

  // **************************************************************************
  // Private functions.
  // **************************************************************************

private:
  static bool parseTextLine(string line, int numValues, double *values);

};

#endif

// ****************************************************************************
