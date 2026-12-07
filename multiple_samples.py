from pcg_features import PCGFeatureExtractor

REPO = r'C:\research\Heart-and-Lung-Signal-Quality-Estimation'
FOLDER = r'C:\research\pcg'

with PCGFeatureExtractor(REPO) as extractor:
    # All available features: selected = extractor.available_features()
    selected = ['audio_var', 'audio_zcr', 'audio_skew',
                'power_freq_centroid', 'power_hn']
    extractor.extract_batch(FOLDER, selected_features=selected,
                            output_csv='selected_pcg_features.csv')
