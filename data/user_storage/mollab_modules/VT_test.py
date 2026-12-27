"""
protocol.comment(f'current liquid volume =  {color_source_tube.current_liquid_volume()}')
protocol.comment(f'current_height VT = {current_height}')
protocol.comment(f'current height API = {color_source_tube.current_liquid_height() }')
"""
# Settings
simulate = True

# IMPORT STATEMENTS============================================================
# This region contains basic python/opentrons stuff
# =============================================================================
#### Import opentrons protocol API v2
from opentrons import protocol_api
#### For simulating in the app, set pathway to modules
import sys
sys.path.append("O:/")
sys.path.append("/mnt/c/Program files/Opentrons")
sys.path.append("/home/maartje/GitHub/OT2/")

#### Import mollab protocol module
from data.user_storage.mollab_modules import LabWare_v6 as LW
from data.user_storage.mollab_modules import VolumeTracking as VT
from data.user_storage.mollab_modules import VolumeTracking_v3 as VT3
# =============================================================================

# METADATA=====================================================================
# This region contains metadata that will be used by the app while running
# =============================================================================
metadata = {'author': 'NIOZ Molecular Ecology',
            'protocolName': 'Volume_tracking test protocol',
            'description': 'protocol to test volume tracking'}
requirements = {'apiLevel': '2.27', 'robotType': 'OT-2'}
# =============================================================================

# PARAMETERS===================================================================
# This region contains all parameters that can be changed
# =============================================================================
def add_parameters(parameters: protocol_api.Parameters):
    parameters.add_str(variable_name="tube_type",
                        display_name="tube type",
                        choices=[
                            {"display_name": "1.5mL tubes", "value": "1.5mL_tubes"},
                            {"display_name": "5mL screwcap tubes", "value": "5mL_screwcap_tubes"},
                            {"display_name": "5mL snapcap tubes", "value": "5mL_snapcap_tubes"},
                            {"display_name": "15mL tubes", "value": "15mL_tubes"},
                            {"display_name": "50mL tubes", "value": "50mL_tubes"},
                            {"display_name": "12 Well Reservoir", "value": "12_Well_Reservoir"},
                            {"display_name": "tipone box 250ml reservoir", "value": "tipone_box_250ml_reservoir"},
                            {"display_name": "integra 3 reservoir 10000ul", "value": "integra_3_reservoir_10000ul"}
                            ],
                        default="5mL_screwcap_tubes")
    parameters.add_int(variable_name="initial_volume",
                        display_name="initial volume",
                        description="What volume is in your tube at the start",
                        default=1000,
                        minimum=0,
                        maximum=50000,
                        unit="µL")
    #### Starting tips
    # P20
    parameters.add_str(variable_name="starting_tip_p20_row",    
                       display_name="starting tip p20 row",
                       choices=[
                           {"display_name": "A", "value": "A"},
                           {"display_name": "B", "value": "B"},
                           {"display_name": "C", "value": "C"},
                           {"display_name": "D", "value": "D"},
                           {"display_name": "E", "value": "E"},
                           {"display_name": "F", "value": "this_is_not_false"},
                           {"display_name": "G", "value": "G"},
                           {"display_name": "H", "value": "H"}
                           ],
                       default="A")
    parameters.add_int(variable_name="starting_tip_p20_column",    
                       display_name="starting tip p20 column",
                       choices=[
                           {"display_name": "1", "value": 1},
                           {"display_name": "2", "value": 2},
                           {"display_name": "3", "value": 3},
                           {"display_name": "4", "value": 4},
                           {"display_name": "5", "value": 5},
                           {"display_name": "6", "value": 6},
                           {"display_name": "7", "value": 7},
                           {"display_name": "8", "value": 8},
                           {"display_name": "9", "value": 9},
                           {"display_name": "10", "value": 10},
                           {"display_name": "11", "value": 11},
                           {"display_name": "12", "value": 12}
                           ],
                       default=1) 
    # P300
    parameters.add_str(variable_name="starting_tip_p300_row",    
                       display_name="starting tip p300 row",
                       choices=[
                           {"display_name": "A", "value": "A"},
                           {"display_name": "B", "value": "B"},
                           {"display_name": "C", "value": "C"},
                           {"display_name": "D", "value": "D"},
                           {"display_name": "E", "value": "E"},
                           {"display_name": "F", "value": "this_is_not_false"},
                           {"display_name": "G", "value": "G"},
                           {"display_name": "H", "value": "H"}
                           ],
                       default="A")
    parameters.add_int(variable_name="starting_tip_p300_column",    
                       display_name="starting tip p300 column",
                       choices=[
                           {"display_name": "1", "value": 1},
                           {"display_name": "2", "value": 2},
                           {"display_name": "3", "value": 3},
                           {"display_name": "4", "value": 4},
                           {"display_name": "5", "value": 5},
                           {"display_name": "6", "value": 6},
                           {"display_name": "7", "value": 7},
                           {"display_name": "8", "value": 8},
                           {"display_name": "9", "value": 9},
                           {"display_name": "10", "value": 10},
                           {"display_name": "11", "value": 11},
                           {"display_name": "12", "value": 12}
                           ],
                       default=1)    

def run(protocol: protocol_api.ProtocolContext):
    plankton = protocol.params
# =============================================================================

## CONVERTING VARIABLES========================================================
## ============================================================================
    #### Starting tips
    if plankton.starting_tip_p20_row == 'this_is_not_false':
        starting_tip_p20_row = 'F'
    else:
        starting_tip_p20_row = plankton.starting_tip_p20_row
    if plankton.starting_tip_p300_row == 'this_is_not_false':
        starting_tip_p300_row = 'F'
    else:
        starting_tip_p300_row = plankton.starting_tip_p300_row
    
    # Combining the row-variable with the column-variable to create starting tip
    starting_tip_p20 = starting_tip_p20_row + str(plankton.starting_tip_p20_column)
    starting_tip_p300 = starting_tip_p300_row + str(plankton.starting_tip_p300_column)
# =============================================================================

# =============================================================================
# LOADING LABWARE AND PIPETTES=================================================
# =============================================================================
    #### Pipette tips
    tips_p20 = LW.loading_tips(simulate,
                               'tipone_20uL',
                               1,
                               [1],
                               protocol)
    tips_p300 = LW.loading_tips(simulate,
                               'opentrons_200uL',
                               1,
                               [4],
                               protocol)
    #### PIPETTES
    left_pipette, right_pipette = LW.loading_pipettes('P20',
                                                      'P300',
                                                      tips_p20,
                                                      starting_tip_p20, 
                                                      tips_p300,
                                                      starting_tip_p300,
                                                      protocol)
    #### Tubes
    tube_rack = LW.loading_tube_racks(simulate = simulate,
                                      tube_type = plankton.tube_type,
                                      reagent_type = 'Water',
                                      amount = 1,
                                      deck_positions = [2],
                                      protocol = protocol)
    tubes = LW.multiple_reagent_tube_locations_2_0(source_racks = tube_rack,
                                                   specific_columns = False,
                                                   skip_wells = False,
                                                   reagent_and_numbers_dict = {'water': [1,plankton.initial_volume], 'destination': [1,1]},
                                                   protocol = protocol)
# =============================================================================

## LIGHTS======================================================================
## ============================================================================
    protocol.set_rail_lights(True)
## ============================================================================
    protocol.comment(str(tubes))

# # Initialize volume tracking
# current_height = VT.cal_start_height(tube_type, initial_volume)

# print(f"\nTube: {tube_type}")
# print(f"VT Initial volume: {initial_volume} µL")
# print(f"VT Initial height: {current_height:.2f} mm")

# # Simulate pipetting
# actions = [
#     ('emptying', 100),
#     ('emptying', 100),
#     ('emptying', 200),
#     ('emptying', 200),
#     ('filling', 300),
#     ('emptying', 500),
# ]

# print("\nVolume tracking:")

# for direction, volume in actions:
#     current_height, pip_height, bottom_reached = VT.volume_tracking(
#         tube_type,
#         volume,
#         current_height,
#         direction
#     )

#     print(
#         f"{direction:10} | "
#         f"{volume:4} µL | "
#         f"Height: {current_height:6.2f} mm | "
#         f" Pipette: {pip_height:6.2f} mm | "
#         f"Bottom reached: {bottom_reached}"
#     )