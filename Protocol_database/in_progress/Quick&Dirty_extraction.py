# IMPORT STATEMENTS============================================================
# This region contains basic python/opentrons stuff
# =============================================================================
simulate = True
#### Import opentrons protocol API v2
from opentrons import protocol_api
#### Import math 
import math ## To do some calculations
#### For simulating in the app, set pathway to modules
import sys
sys.path.append("O:/")
sys.path.append("/mnt/c/Program files/Opentrons")
sys.path.append("/home/maartje/GitHub/OT2/")
#### Import mollab protocol module
from data.user_storage.mollab_modules import Pipetting_Modules_v6 as PM
from data.user_storage.mollab_modules import LabWare_v3 as LW
# =============================================================================

# METADATA=====================================================================
# This region contains metadata that will be used by the app while running
# =============================================================================
metadata = {'author': 'NIOZ Molecular Ecology',
            'protocolName': 'Quick & Dirty DNA extraction V1',
            'description': 'Quick & Dirty DNA extraction'
            }
requirements = {'apiLevel': '2.27', 'robotType': 'OT-2'}
# =============================================================================

# PARAMETERS===================================================================
# This region contains all parameters that can be changed
# =============================================================================
def add_parameters(parameters: protocol_api.Parameters):
    #### Samples
    parameters.add_int(variable_name="number_of_samples",
                       display_name="How many samples do you have?",
                       description="Number of samples you want to dilute. Max is 96 samples.",
                       default=96,
                       minimum=0,
                       maximum=96,
                       unit="samples")
    parameters.add_int(variable_name="extraction_final_volume",
                       display_name="extraction final volume",
                       description="In how much liquid do you want your extract?",
                       default=100,
                       minimum=0,
                       maximum=200,
                       unit="µl")
def run(protocol: protocol_api.ProtocolContext):
    plankton = protocol.params
# =============================================================================

## CONVERTING VARIABLES========================================================
## ============================================================================
    #### Number of samples
    half_column_tubes = plankton.number_of_samples % 8
    extra_tubes = 0
    if half_column_tubes > 0:
        extra_tubes = 8 - half_column_tubes
        final_number_of_samples = plankton.number_of_samples + extra_tubes
        protocol.comment(f"{extra_tubes} extra negative controls are added to fill up to entire columns. "
                            "This is necesarry to accomodate the multichannel pipette")
    else:
        final_number_of_samples = plankton.number_of_samples
# =============================================================================

## CALCULATED VARIABLES========================================================
## ============================================================================
    #### Pipetting variables
    # Calculates all the volumes that needs to be pipetted
    NaOH_per_sample = plankton.extraction_final_volume * 0.2
    total_NaOH = NaOH_per_sample * final_number_of_samples
    HCl_per_sample = plankton.extraction_final_volume * 0.8
    total_HCl = HCl_per_sample * final_number_of_samples
# =============================================================================  

# LOADING LABWARE AND PIPETTES=================================================
# =============================================================================
    #### PIPETTE TIPS
    tips_300 = LW.loading_tips(simulate = simulate,
                               tip_type = 'tipone_300uL',
                               amount = 2,
                               deck_positions = [5,2],
                               protocol = protocol)


    #### PIPETTES       
    p300_right = protocol.load_instrument('p300_multi_gen2',
                                          'right',
                                          tips_300)

    #### HARDWARE MODULES
    # Loading temperature module
    temp_mod = protocol.load_module(module_name="temperature module gen2", 
                                    location="9")
    # Loading adapter on temparature module
    temp_adapter = temp_mod.load_adapter("opentrons_96_well_aluminum_block")
    # Loading plate on hardware modules
    temp_plate = temp_adapter.load_labware("biorad_96_wellplate_200ul_pcr")
  
    #### LABWARE
    # RESERVOIRS
    reagent_reservoir = LW.loading_tube_racks(simulate = simulate,
                                              tube_type = 'integra_3_reservoir_10000ul', #12_Well_Reservoir
                                              reagent_type = 'other',
                                              amount = 1,
                                              deck_positions = [3],
                                              protocol = protocol)
    NaOH = LW.tube_locations(source_racks = reagent_reservoir,
                             specific_columns = False,
                             skip_wells = False,
                             number_of_tubes = 1,
                             reagent_type = "water", 
                             volume = total_NaOH,
                             protocol = protocol)
    HCl = LW.tube_locations(source_racks = reagent_reservoir,
                            specific_columns = False,
                            skip_wells = [0],
                            number_of_tubes = math.ceil(total_HCl / 10000),
                            reagent_type = "Qmix", 
                            volume = total_HCl / math.ceil(total_HCl / 10000),
                            protocol = protocol) 
# =============================================================================

# LIGHTS ON====================================================================
# =============================================================================
    protocol.set_rail_lights(True)
# =============================================================================

# THE ACTUAL PIPETTING=========================================================
# ============================================================================= 
    protocol.pause("Put a plate with blood samples into the temperature module")

    # Heat up to 55°C
    protocol.comment("Heating up to 55°C")
    temp_mod.set_temperature(celsius=55)

    # Incubate for 10 min to evaporate Ethanol
    protocol.comment("Incubating at 55°C for 10 minutes")
    protocol.delay(minutes=10)

    # Add NaOH
    # PM.aliquoting_reagent_multichannel()


# =============================================================================

# LIGHTS OFF===================================================================
# =============================================================================
    protocol.set_rail_lights(False)
# =============================================================================