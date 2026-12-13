# Anomaly-Detector-Python-ENGF0001

This is the anomaly detector for the data analysis section of the ENGF0001 Challenge 2 Bioreactor.

It runs on simulated data provided by UCL over an MQTT subscription in real time, publishing samples in JSON format once per second.

I (Nay Tun) will most likely be running the detector on my own laptop beside and separate from the bioreactor system as it runs on simulated data and is not intertwined with the bioreactor directly. Instructions to run the program are below nonetheless.

To run the program, ensure `paho-mqtt` and `matplotlib` are installed (in your python environment):

```
pip install paho-mqtt

pip install matplotlib
```

Then simply enter in the command line:

```Python
python main.py
```

The detector will be running on the `three_faults` stream, as `variable_setpoints` is said to be optional from the PDF assignment brief.
