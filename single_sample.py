from pcg_features import PCGFeatureExtractor

REPO = r"C:\Users\ajab0006\Downloads\PCG_Features\Heart-and-Lung-Signal-Quality-Estimation"
PCG = r"C:\Users\ajab0006\Downloads\PhD Work\PhD_1st_Project\1st_paper_deep+hancrafted_features fusion\train_data\10034_PV.wav"

with PCGFeatureExtractor(REPO) as extractor:
    print('All source MATLAB SQI features:')
    print('\n'.join(extractor.available_features()))
    selected = ['audio_var', 'audio_zcr', 'audio_skew',
                'power_freq_centroid', 'power_hn']
    print(extractor.extract_single(PCG, selected))
    # To extract everything instead, use:
    # print(extractor.extract_single(PCG))
